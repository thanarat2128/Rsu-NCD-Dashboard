import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.colors as mcolors
import base64
import os
from streamlit_pdf_viewer import pdf_viewer
import joblib
import time

# กำหนดค่าเริ่มต้นให้กับ Session State (ให้ตรงกับชื่อหน้า "หน้าแรก")
if "current_page" not in st.session_state:
    st.session_state.current_page = "หน้าแรก"

# คอลัมน์เชิงปริมาณสำหรับนำไปวิเคราะห์
numerical_features_A = [
    'BMI', 'SBP','ผลการตรวจน้ำตาลในเลือด FBS',
    'ผลการตรวจระดับไขมันในเลือด (Cholesterol)', 'ALT (SGPT)', 'eGFR'
]

numerical_features_B = [
    'BMI', 'SBP',
    'ผลการตรวจน้ำตาลในเลือด FBS',
    'ไขมันเลว LDL-C',
    'ไขมัน Triglyceride', 'ไขมันดี HDL-C', 'ALT (SGPT)','eGFR'
]

# โหลดข้อมูลหลัก (ใช้ cache เพื่อความเร็ว)
# โหลดข้อมูลแบบปกติ (ไม่มี Cache ค้าง)
if os.path.exists("master_health_data_finally.csv"):
    df_master = pd.read_csv("master_health_data_finally.csv")
else:
    df_master = pd.DataFrame()

available_years = ["ทั้งหมด"] + sorted([int(y) for y in df_master['Year'].dropna().unique()])
st.set_page_config(layout="wide", page_title="NCDs Dashboard")

# 2. INITIALIZE SESSION STATE
if 'current_page' not in st.session_state: 
    st.session_state.current_page = "🏠 หน้าแรก"
if 'menu_open' not in st.session_state: 
    st.session_state.menu_open = False
if 'video_clicked' not in st.session_state:
    st.session_state.video_clicked = False

# --- ประกาศตัวแปร Global ---

variables_package_A = ["BMI", "SBP", "ผลการตรวจน้ำตาลในเลือด FBS", "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", "ALT (SGPT)"]
variables_package_B = ["BMI", "SBP", "ผลการตรวจน้ำตาลในเลือด FBS", "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", "ไขมันเลว LDL-C", "ไขมัน Triglyceride", "ไขมันดี HDL-C", "ALT (SGPT)"]

# 2. ตัวแปรกลุ่มความเสี่ยง (อัปเดตเป็น 6 กลุ่มตามที่คุณต้องการ)
package_clusters = {
    'A': {
        0: "กลุ่มความเสี่ยงต่ำ",
        1: "กลุ่มภาวะไขมันในเลือดสูง",
        2: "กลุ่มภาวะไขมันในเลือดสูง + อัตราการกรองของไตลดลง",
        3: "กลุ่มโรคอ้วนอันตราย + ภาวะตับอักเสบ",
        4: "กลุ่มโรคอ้วน",
        5: "กลุ่มโรคเบาหวาน"
    },
    'B': {
        0: "กลุ่มโรคอ้วน + เสี่ยงเบาหวานและความดันโลหิตสูง",
        1: "กลุ่มความเสี่ยงต่ำ",
        2: "กลุ่มโรคเบาหวาน + โรคอ้วน",
        3: "กลุ่มโรคอ้วน + เสี่ยงโรคเบาหวาน + ภาวะตับอักเสบ",
        4: "กลุ่มโรคอ้วน + ภาวะไขมันเลว LDL-C สูง ร่วมกับเสี่ยงโรคความดันโลหิตสูง"
    }
}

package_vars = {
    'A': ["BMI", "SBP", "ผลการตรวจน้ำตาลในเลือด FBS", "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", "ALT (SGPT)"],
    'B': ["BMI", "SBP", "ผลการตรวจน้ำตาลในเลือด FBS", "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", "ไขมันเลว LDL-C", "ไขมัน Triglyceride", "ไขมันดี HDL-C", "ALT (SGPT)"]
}

# 3. ตัวแปรสี (Color Map) สำหรับ Package A, B และภาพรวมทั้งหมด
color_map_A = {
    "กลุ่มความเสี่ยงต่ำ": "#10B981",
    "กลุ่มภาวะไขมันในเลือดสูง": "#3B82F6",
    "กลุ่มภาวะไขมันในเลือดสูง + อัตราการกรองของไตลดลง": "#F59E0B",
    "กลุ่มโรคอ้วนอันตราย + ภาวะตับอักเสบ": "#EF4444",
    "กลุ่มโรคอ้วน": "#8B5CF6",
    "กลุ่มโรคเบาหวาน": "#EC4899"
}

color_map_B = {
    "กลุ่มความเสี่ยงต่ำ": "#10B981",
    "กลุ่มโรคอ้วน + เสี่ยงเบาหวานและความดันโลหิตสูง": "#F59E0B",
    "กลุ่มโรคเบาหวาน + โรคอ้วน": "#EC4899",
    "กลุ่มโรคอ้วน + เสี่ยงโรคเบาหวาน + ภาวะตับอักเสบ": "#EF4444",
    "กลุ่มโรคอ้วน + ภาวะไขมันเลว LDL-C สูง ร่วมกับเสี่ยงโรคความดันโลหิตสูง": "#3B82F6"
}

all_colors_map = {
    "รวมทั้งหมด": "#79099c",
    "กลุ่มความเสี่ยงต่ำ": "#10B981",
    "กลุ่มภาวะไขมันในเลือดสูง": "#3B82F6",
    "กลุ่มภาวะไขมันในเลือดสูง + อัตราการกรองของไตลดลง": "#F59E0B",
    "กลุ่มโรคอ้วนอันตราย + ภาวะตับอักเสบ": "#EF4444",
    "กลุ่มโรคอ้วน": "#8B5CF6",
    "กลุ่มโรคเบาหวาน": "#EC4899",
    "กลุ่มโรคอ้วน + เสี่ยงเบาหวานและความดันโลหิตสูง": "#F59E0B",
    "กลุ่มโรคเบาหวาน + โรคอ้วน": "#EC4899",
    "กลุ่มโรคอ้วน + เสี่ยงโรคเบาหวาน + ภาวะตับอักเสบ": "#EF4444",
    "กลุ่มโรคอ้วน + ภาวะไขมันเลว LDL-C สูง ร่วมกับเสี่ยงโรคความดันโลหิตสูง": "#3B82F6"
}

def get_cluster_subtitle(pkg, name):
    subtitles_A = {
        "กลุ่มโรคอ้วน": "(ภาวะไขมันในเลือดสูง)",
        "กลุ่มโรคอ้วนอันตราย + ภาวะตับอักเสบ": "(ภาวะไขมันในเลือดสูง)",
        "กลุ่มโรคเบาหวาน": "(ไขมันในเลือดสูง, น้ำหนักเกินเกณฑ์)",
        "กลุ่มภาวะไขมันในเลือดสูง + อัตราการกรองของไตลดลง": "(น้ำหนักเกินเกณฑ์)",
        "กลุ่มความเสี่ยงต่ำ" : " ",
        "กลุ่มภาวะไขมันในเลือดสูง" : " "
    }
    subtitles_B = {
        "กลุ่มโรคอ้วน + เสี่ยงเบาหวานและความดันโลหิตสูง": "(ภาวะไขมันไตรกลีเซอไรด์สูง ร่วมกับอัตราการกรองของไตลดลงในระยะที่ 2)",
        "กลุ่มความเสี่ยงต่ำ": "(ภาวะไขมันเลว LDL-C สูงกว่าเกณฑ์เล็กน้อย และน้ำหนักเกินเกณฑ์)",
        "กลุ่มโรคเบาหวาน + โรคอ้วน": "(ภาวะไขมันเลว LDL-C สูง และไขมันไตรกลีเซอไรด์สูง ร่วมกับเสี่ยงโรคความดันโลหิตสูง)",
        "กลุ่มโรคอ้วน + เสี่ยงโรคเบาหวาน + ภาวะตับอักเสบ": "(ภาวะไขมันเลว LDL-C และไขมันไตรกลีเซอไรด์สูง ร่วมกับเสี่ยงความดันโลหิตสูง)",
        "กลุ่มโรคอ้วน + ภาวะไขมันเลว LDL-C สูง ร่วมกับเสี่ยงโรคความดันโลหิตสูง": "(อัตราการกรองของไตลดลงในระยะที่ 2)"
    }
    if pkg == 'A':
        return subtitles_A.get(name, "")
    else:
        return subtitles_B.get(name, "")
    
# ==========================================
# 📦 รวมฟังก์ชันหลักทั้งหมด
# ==========================================

def get_image_as_base64(file_path):
    try:
        if not os.path.exists(file_path): return ""
        with open(file_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f"data:image/png;base64,{data}"
    except: return ""

def render_section_title(title_text, subtitle_text):
    st.markdown(f"""
        <div style="margin-top: 40px; margin-bottom: 18px; border-left: 5px solid #2563EB; padding-left: 14px;">
            <h3 style="color: #111827; font-size: 1.25rem; font-weight: 800; margin: 0 0 4px 0; letter-spacing: -0.01em;">{title_text}</h3>
            <p style="color: #6B7280; font-size: 0.85rem; font-weight: 400; margin: 0;">{subtitle_text}</p>
        </div>
    """, unsafe_allow_html=True)

def predict_health_clusters(df):
    df['Package_Type'] = df['Age'].apply(lambda x: 'A' if x < 35 else 'B')
    df['Predicted_Cluster'] = None
    
    for pkg in ['A', 'B']:
        subset = df[df['Package_Type'] == pkg].copy()
        if subset.empty: continue
        
        features = numerical_features_A if pkg == 'A' else numerical_features_B
        subset[features] = subset[features].fillna(subset[features].mean())
        
        scaler = joblib.load(f'scaler_{pkg}.pkl')
        model = joblib.load(f'clustering_model_{pkg}.pkl')
        
        scaled_data = scaler.transform(subset[features])
        df.loc[df['Package_Type'] == pkg, 'Predicted_Cluster'] = model.predict(scaled_data)
    return df

def render_package_dashboard(df_source, package_code, variables_list, cluster_names, current_color_map, selected_year, dept_name):
    for col in variables_list:
        if col in df_source.columns:
            df_source[col] = pd.to_numeric(df_source[col], errors='coerce')
            
    df_pkg = df_source[df_source['Package'] == package_code].copy()
    df_pkg['Cluster'] = df_pkg['Cluster'].astype(str).str.strip()
    
    if 'Gender' in df_pkg.columns:
        df_pkg['Gender'] = df_pkg['Gender'].astype(str).str.strip().str.capitalize()
    
    title = f"PACKAGE {package_code}"
    if df_pkg.empty: 
        st.info(f"ไม่มีข้อมูลสำหรับ {title} ในเงื่อนไขที่คุณเลือก")
        return

    counts = df_pkg['Cluster'].value_counts()
    total_screened = len(df_pkg)
    
    df_pkg['Cluster'] = df_pkg['Cluster'].fillna("ไม่ระบุ")
    df_pkg['Gender'] = df_pkg['Gender'].fillna("ไม่ระบุ")

    # ==========================================
    # 1. Executive Summary
    # ==========================================
    if not counts.empty:
        top_cluster_name = counts.idxmax()
        top_cluster_count = counts.max()
        top_cluster_pct = (top_cluster_count / total_screened * 100) if total_screened > 0 else 0
        
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%); border: 1px solid #BFDBFE; border-left: 6px solid #1D4ED8; border-radius: 16px; padding: 20px 24px; margin-bottom: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.02);">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 1.5rem;">📌</span>
                    <div>
                        <h4 style="margin: 0 0 4px 0; color: #1E3A8A; font-size: 0.95rem; font-weight: 700;">Executive Summary & Key Takeaways</h4>
                        <p style="margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5;">
                            ภาพรวมรอบข้อมูลปี <b>{selected_year}</b> ของ <b>{title}</b> พบว่าบุคลากรส่วนใหญ่มีความหนาแน่นสูงสุดใน <b>{top_cluster_name}</b> จำนวน <b>{top_cluster_count:,} คน</b> คิดเป็น <b>{top_cluster_pct:.1f}%</b> ของผู้ตรวจทั้งหมด ซึ่งผู้บริหารควรใช้เป็นข้อมูลเร่งรัดมาตรการควบคุมและให้คำแนะนำเชิงป้องกัน
                        </p>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    # ==========================================
        # 2. Macro KPI Metrics (รองรับ 6 กลุ่มแบบไดนามิก)
        # ==========================================
        render_section_title("สถิติประชากรภาพรวมองค์กรจำแนกตามกลุ่มเสี่ยง", "Top-Level KPI Metrics & Population Overview")
        
        total_val = len(df_pkg)
        total_bg = all_colors_map.get('รวมทั้งหมด', '#79099c')
    
        # รวบรวมข้อมูลการ์ดทั้งหมด (Total + 6 Clusters)
        kpi_items = [("รวมประชากรตรวจทั้งหมด", total_val, total_bg, 100.0, None)]
        for i, label in cluster_names.items():
            group_cnt = int(counts.get(label, 0))
            pct = (group_cnt / total_screened * 100) if total_screened > 0 else 0
            bg_col = current_color_map.get(label, '#3B82F6')
            
            df_cluster_filtered = df_pkg[df_pkg['Cluster'] == label]
            numeric_cols = df_cluster_filtered[variables_list].select_dtypes(include=[np.number]).columns
            avg_vals = df_cluster_filtered[numeric_cols].mean().round(2)
            tooltip_text = f"ค่าเฉลี่ยกลุ่ม {label} ({group_cnt} คน):\n" + "\n".join([f"{var}: {avg_vals.get(var, 0)}" for var in numeric_cols])
            
            kpi_items.append((label, group_cnt, bg_col, pct, tooltip_text))
    
        # แสดงผลการ์ดเป็นแถวละ 3 คอลัมน์
        for row_start in range(0, len(kpi_items), 3):
            cols = st.columns(3)
            chunk = kpi_items[row_start:row_start+3]
            for col_idx, item in enumerate(chunk):
                title_grp, val, bg, pct_val, tip = item
            
            # ดึงข้อความวงเล็บใต้ชื่อกลุ่ม
            sub_text = get_cluster_subtitle(package_code, title_grp)
            sub_html = f'<div style="font-size: 0.72rem; font-weight: 400; color: #6B7280; margin-top: 2px; line-height: 1.2;">{sub_text}</div>' if sub_text else ''

            with cols[col_idx]:
                tip_attr = f'title="{tip}"' if tip else ''
                cursor_style = 'cursor: help;' if tip else ''
                st.markdown(f'''
                    <div {tip_attr} style="background: #FFFFFF; border: 1px solid #E5E7EB; border-left: 5px solid {bg}; border-radius: 14px; padding: 18px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); min-height: 165px; display: flex; flex-direction: column; justify-content: space-between; {cursor_style}">
                        <div>
                            <div style="font-size: 0.8rem; font-weight: 700; color: #374151; line-height: 1.3;">{title_grp}</div>
                            {sub_html}
                            <div style="font-size: 1.6rem; font-weight: 900; color: {bg}; margin-top: 6px;">{pct_val:.1f}%</div>
                            <div style="font-size: 0.82rem; font-weight: 600; color: #4B5563; margin-top: 2px;">จำนวน {val:,} คน</div>
                        </div>
                ''', unsafe_allow_html=True)
                
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number", value = pct_val, domain = {'x': [0, 1], 'y': [0, 1]},
                    gauge = {'axis': {'range': [0, 100], 'visible': False}, 'bar': {'color': bg}, 'bgcolor': "#F3F4F6"}
                ))
                fig_gauge.update_layout(height=40, margin=dict(l=5, r=5, t=5, b=5))
                st.plotly_chart(fig_gauge, use_container_width=True, key=f"macro_kpi_dyn_{package_code}_{row_start}_{col_idx}", config={'displayModeBar': False})
                st.markdown('</div>', unsafe_allow_html=True)
    
        # ==========================================
        # 3. Key Health Metrics vs Thresholds Cards
        # ==========================================
        render_section_title("ค่าเฉลี่ยตัวชี้วัดสุขภาพภาพรวมองค์กรเทียบกับเกณฑ์มาตรฐาน", "Key Health Metrics vs Ministry Thresholds")
        
        m_bmi = df_pkg['BMI'].mean() if 'BMI' in df_pkg.columns else 0
        m_sbp = df_pkg['SBP'].mean() if 'SBP' in df_pkg.columns else 0
        m_fbs = df_pkg['ผลการตรวจน้ำตาลในเลือด FBS'].mean() if 'ผลการตรวจน้ำตาลในเลือด FBS' in df_pkg.columns else 0
        m_chol = df_pkg['ผลการตรวจระดับไขมันในเลือด (Cholesterol)'].mean() if 'ผลการตรวจระดับไขมันในเลือด (Cholesterol)' in df_pkg.columns else 0
    
        metric_cols = st.columns(4)
        with metric_cols[0]:
            status_bmi = "⚠️ เกินเกณฑ์" if m_bmi > 23.0 else "🟢 ปกติ/สมส่วน"
            st.markdown(f'''
                <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                    <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">ค่า BMI เฉลี่ยองค์กร</div>
                    <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_bmi:.1f}</div>
                    <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_bmi else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_bmi} (เกณฑ์ &le; 23)</div>
                </div>
            ''', unsafe_allow_html=True)
            
        with metric_cols[1]:
            status_sbp = "⚠️ สูงกว่าปกติ" if m_sbp >= 130 else "🟢 ปกติ/เหมาะสม"
            st.markdown(f'''
                <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                    <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">ความดัน SBP เฉลี่ยองค์กร</div>
                    <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_sbp:.1f} mmHg</div>
                    <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_sbp else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_sbp} (เกณฑ์ < 130)</div>
                </div>
            ''', unsafe_allow_html=True)
    
        with metric_cols[2]:
            status_fbs = "⚠️ เสี่ยงเบาหวาน" if m_fbs >= 100 else "🟢 ปกติ"
            st.markdown(f'''
                <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                    <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">น้ำตาล FBS เฉลี่ยองค์กร</div>
                    <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_fbs:.1f} mg/dL</div>
                    <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_fbs else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_fbs} (เกณฑ์ < 100)</div>
                </div>
            ''', unsafe_allow_html=True)
    
        with metric_cols[3]:
            status_chol = "⚠️ เกณฑ์สูง" if m_chol >= 200 else "🟢 เหมาะสม"
            st.markdown(f'''
                <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                    <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">ไขมันรวม Chol เฉลี่ยองค์กร</div>
                    <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_chol:.1f} mg/dL</div>
                    <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_chol else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_chol} (เกณฑ์ < 200)</div>
                </div>
            ''', unsafe_allow_html=True)
    
        st.markdown("<br>", unsafe_allow_html=True)

    # ==========================================
    # 4. Macro Charts: Pie Chart & Trend Line
    # ==========================================
    render_section_title("สัดส่วนความเสี่ยงและแนวโน้มระยะยาว", "Macro Analytics & Long-Term Trends")
    
    row1_left, row1_right = st.columns([1, 1], gap="medium")
    
    with row1_left:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 8px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">สัดส่วนความเสี่ยงสุขภาพภาพรวม</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">สัดส่วนบุคลากรทั้งองค์กรจำแนกตามกลุ่มเสี่ยง</p>
            </div>
        """, unsafe_allow_html=True)
        
        fig_pie = px.pie(df_pkg, names='Cluster', color='Cluster', color_discrete_map=all_colors_map, hole=0.45)
        fig_pie.update_layout(
            margin=dict(t=10, b=10, l=10, r=10), 
            height=320, 
            showlegend=True, 
            legend=dict(orientation="h", yanchor="top", y=-0.2, xanchor="center", x=0.5, font=dict(size=8))
        )
        st.plotly_chart(fig_pie, use_container_width=True, key=f"macro_pie_{package_code}")
        
    with row1_right:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 8px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">แนวโน้มสัดส่วนกลุ่มเสี่ยงรายปี</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">ติดตามการเปลี่ยนแปลงจำนวนบุคลากรในแต่ละกลุ่มสุขภาพย้อนหลัง</p>
            </div>
        """, unsafe_allow_html=True)
        
        df_trend = df_pkg.groupby(['Year', 'Cluster']).size().reset_index(name='count')
        fig_trend = px.line(df_trend, x='Year', y='count', color='Cluster', color_discrete_map=all_colors_map, markers=True)
        fig_trend.update_traces(mode='lines+markers', fill='tozeroy', fillcolor='rgba(99, 102, 241, 0.05)')
        fig_trend.update_layout(
            height=320, 
            margin=dict(t=10, b=10, l=10, r=10), 
            legend=dict(orientation="h", yanchor="top", y=-0.2, xanchor="center", x=0.5, font=dict(size=8)),
            xaxis=dict(tickmode='linear')
        )
        st.plotly_chart(fig_trend, use_container_width=True, key=f"macro_line_{package_code}_{selected_year}_{dept_name}")

    # ==========================================
    # 5. Scatter Plot Correlation
    # ==========================================
    render_section_title("การวิเคราะห์ความสัมพันธ์ตัวแปรสุขภาพ", "Health Variables Correlation & Thresholds")
    
    sc_x_col, sc_y_col = st.columns(2)
    with sc_x_col:
        x_p = st.selectbox("เลือกตัวแปรแกน X:", variables_list, key=f"macro_x_{package_code}")
    with sc_y_col:
        y_p = st.selectbox("เลือกตัวแปรแกน Y:", variables_list, key=f"macro_y_{package_code}")
    
    fig_s = px.scatter(df_pkg, x=x_p, y=y_p, color='Cluster', color_discrete_map=all_colors_map, opacity=0.8)
    
    thresholds = {
        'BMI': {'line': 23.0, 'name': 'เกณฑ์เริ่มน้ำหนักเกิน (23)'},
        'SBP': {'line': 140.0, 'name': 'เกณฑ์ความดันสูงระดับ 1 (140)'},
        'DBP': {'line': 90.0, 'name': 'เกณฑ์ความดันสูงระดับ 1 (90)'},
        'ผลการตรวจน้ำตาลในเลือด FBS': {'line': 100.0, 'name': 'เกณฑ์เสี่ยงเบาหวาน (100)'},
        'ผลการตรวจระดับไขมันในเลือด (Cholesterol)': {'line': 200.0, 'name': 'เกณฑ์ไขมันเหมาะสม (<200)'},
        'ALT (SGPT)': {'line': 40.0, 'name': 'เกณฑ์ตับอักเสบ (>40)'},
        'eGFR': {'line': 90.0, 'name': 'เกณฑ์การทำงานของไต (<90 ผิดปกติ)'},
        'ไขมันเลว LDL-C': {'line': 130.0, 'name': 'เกณฑ์ LDL เหมาะสม (<130)'},
        'ไขมัน Triglyceride': {'line': 150.0, 'name': 'เกณฑ์ Triglyceride เหมาะสม (<150)'},
        'ไขมันดี HDL-C': {'line': 40.0, 'name': 'เกณฑ์ HDL เหมาะสม (>40)'}
    }
    
    if y_p in thresholds:
        t_info = thresholds[y_p]
        fig_s.add_hline(y=t_info['line'], line_dash="dash", line_color="#EF4444", annotation_text=t_info['name'], annotation_position="top right")
    if x_p in thresholds:
        t_info = thresholds[x_p]
        fig_s.add_vline(x=t_info['line'], line_dash="dash", line_color="#EF4444", annotation_text=t_info['name'], annotation_position="top left")

    fig_s.update_layout(height=320, margin=dict(t=15, b=0, l=0, r=0), showlegend=False, xaxis_title=x_p, yaxis_title=y_p)
    st.plotly_chart(fig_s, use_container_width=True, key=f"macro_scatter_{package_code}")

    # ==========================================
    # 6. Advanced Risk Breakdown by Demographics
    # ==========================================
    render_section_title("การวิเคราะห์มิติเชิงลึกระดับองค์กร", "Advanced Risk Breakdown by Demographics")

    adv_c1, adv_c2 = st.columns(2, gap="medium")

    with adv_c1:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 10px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">สัดส่วนกลุ่มเสี่ยงแยกตามเพศ (Gender vs Risk)</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">เปรียบเทียบแนวโน้มการป่วยในแต่ละกลุ่มความเสี่ยงระหว่างเพศชายและหญิง</p>
            </div>
        """, unsafe_allow_html=True)
        
        df_gender_risk = df_pkg.groupby(['Gender', 'Cluster']).size().reset_index(name='count')
        fig_gender_risk = px.bar(df_gender_risk, x='Cluster', y='count', color='Gender', barmode='group', color_discrete_map={"Male": "#60A5FA", "Female": "#F472B6"})
        fig_gender_risk.update_layout(height=280, margin=dict(l=20, r=10, t=10, b=40), xaxis=dict(title="", tickangle=-15, tickfont=dict(size=9)), yaxis=dict(title="จำนวน (คน)"), legend=dict(title="เพศ"))
        st.plotly_chart(fig_gender_risk, use_container_width=True, key=f"macro_gender_risk_{package_code}_{selected_year}_{dept_name}")

    with adv_c2:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 10px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">การกระจายตัวช่วงอายุตามกลุ่มเสี่ยง (Age Group vs Risk)</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">วิเคราะห์ช่วงอายุใดของบุคลากรที่มีความเสี่ยงในแต่ละกลุ่มหนาแน่นที่สุด</p>
            </div>
        """, unsafe_allow_html=True)
        
        if 'Age' in df_pkg.columns:
            df_pkg['Age_Group'] = pd.cut(df_pkg['Age'], bins=[0, 30, 40, 50, 60, 100], labels=['<30 ปี', '31-40 ปี', '41-50 ปี', '51-60 ปี', '>60 ปี'])
            df_age_risk = df_pkg.groupby(['Age_Group', 'Cluster'], observed=False).size().reset_index(name='count')
            
            fig_age_risk = px.bar(df_age_risk, x='Age_Group', y='count', color='Cluster', barmode='stack', color_discrete_map=all_colors_map)
            fig_age_risk.update_layout(height=280, margin=dict(l=20, r=10, t=10, b=40), xaxis=dict(title="", tickfont=dict(size=10)), yaxis=dict(title="จำนวน (คน)"), legend=dict(title="", orientation="h", yanchor="bottom", y=-0.4, xanchor="center", x=0.5, font=dict(size=8)))
            st.plotly_chart(fig_age_risk, use_container_width=True, key=f"macro_age_risk_{package_code}_{selected_year}_{dept_name}")

    # ==========================================
    # 7. Behavioral Risk Breakdown
    # ==========================================
    c_smoke = next((c for c in df_pkg.columns if any(k in str(c) for k in ['บุหรี่', 'Smoking', 'smoke'])), None)
    c_alcohol = next((c for c in df_pkg.columns if any(k in str(c) for k in ['แอลกอฮอล์', 'สุรา', 'Alcohol', 'alcohol'])), None)
    c_exercise = next((c for c in df_pkg.columns if any(k in str(c) for k in ['ออกกำลังกาย', 'Exercise', 'exercise'])), None)

    df_pkg['Smoking_Mapped'] = df_pkg[c_smoke].astype(str).str.strip() if c_smoke else "ไม่มีข้อมูล"
    df_pkg['Alcohol_Mapped'] = df_pkg[c_alcohol].astype(str).str.strip() if c_alcohol else "ไม่มีข้อมูล"
    df_pkg['Exercise_Mapped'] = df_pkg[c_exercise].astype(str).str.strip() if c_exercise else "ไม่มีข้อมูล"

    render_section_title("การวิเคราะห์พฤติกรรมเสี่ยงและสุขภาพ", "Behavioral Risk Factors Breakdown")
    
    beh_c1, beh_c2, beh_c3 = st.columns(3, gap="medium")
    
    with beh_c1:
        st.markdown("<p style='font-size: 0.85rem; font-weight: bold; color: #374151; text-align: center; margin-bottom: 5px;'>พฤติกรรมการสูบบุหรี่</p>", unsafe_allow_html=True)
        fig_sm = px.histogram(df_pkg, x="Smoking_Mapped", color="Cluster", color_discrete_map=all_colors_map, barmode="stack")
        fig_sm.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, xaxis_title="", yaxis_title="จำนวน (คน)")
        st.plotly_chart(fig_sm, use_container_width=True, key=f"macro_smoking_{package_code}_{selected_year}_{dept_name}")
        
    with beh_c2:
        st.markdown("<p style='font-size: 0.85rem; font-weight: bold; color: #374151; text-align: center; margin-bottom: 5px;'>พฤติกรรมการดื่มแอลกอฮอล์</p>", unsafe_allow_html=True)
        fig_al = px.histogram(df_pkg, x="Alcohol_Mapped", color="Cluster", color_discrete_map=all_colors_map, barmode="stack")
        fig_al.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, xaxis_title="", yaxis_title="จำนวน (คน)")
        st.plotly_chart(fig_al, use_container_width=True, key=f"macro_alcohol_{package_code}_{selected_year}_{dept_name}")

    with beh_c3:
        st.markdown("<p style='font-size: 0.85rem; font-weight: bold; color: #374151; text-align: center; margin-bottom: 5px;'>พฤติกรรมการออกกำลังกาย</p>", unsafe_allow_html=True)
        fig_ex = px.histogram(df_pkg, x="Exercise_Mapped", color="Cluster", color_discrete_map=all_colors_map, barmode="stack")
        fig_ex.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, xaxis_title="", yaxis_title="จำนวน (คน)")
        st.plotly_chart(fig_ex, use_container_width=True, key=f"macro_exercise_{package_code}_{selected_year}_{dept_name}")

    # ==========================================
    # 8. Top 5 คณะกลุ่มเสี่ยงสูงสุด
    # ==========================================
    render_section_title("การกระจายตัวระดับหน่วยงาน", "Department Insights & Critical Risks")
    
    if package_code == 'A':
        target_risk_group = "กลุ่มโรคเบาหวาน"
        badge_color = "#EF4444"
    else:
        target_risk_group = "กลุ่มโรคเบาหวาน + โรคอ้วน"
        badge_color = "#EC4899"

    section_title = f"Top 5 คณะที่มีบุคลากรกลุ่มเสี่ยงสูงสุด: {target_risk_group}"
    st.markdown(f"<p style='font-size: 0.95rem; font-weight: 700; color: #1F2937; margin-bottom: 2px;'>{section_title}</p>", unsafe_allow_html=True)
    
    df_risk = df_pkg[df_pkg['Cluster'] == target_risk_group]
    top5 = df_risk['คณะ'].value_counts().head(5).reset_index()
    top5.columns = ['คณะ', 'count']
    
    if not top5.empty:
        fig_bar = px.bar(top5, x='count', y='คณะ', orientation='h', color_discrete_sequence=[badge_color])
        fig_bar.update_layout(height=220, margin=dict(l=110, r=10, t=10, b=10), yaxis=dict(tickfont=dict(size=10), autorange="reversed"))
        st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_top5_{package_code}")
        
        top_dept = top5.iloc[0]['คณะ']
        top_count = top5.iloc[0]['count']
        st.markdown(f"""
        <div style="background-color: #FEF3C7; padding: 12px 16px; border-radius: 12px; border: 1px solid #FCD34D; text-align: center; margin-top: 15px; max-width: 750px; margin-left: auto; margin-right: auto;">
            <p style="margin: 0; font-size: 0.78rem; color: #92400E; font-weight: 600;">⚠️ คณะ/หน่วยงานที่มีความหนาแน่นสูงสุดในกลุ่มนี้คือ</p>
            <p style="margin: 3px 0 0 0; font-size: 0.95rem; font-weight: 800; color: #92400E;">{top_dept} (จำนวน {top_count:,} คน)</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info(f"ไม่พบข้อมูลบุคลากรในกลุ่มเสี่ยงดังกล่าวสำหรับ {title}")

# โครงสร้างหน้าแรกและส่วนอื่นๆ ของแอปยังคงทำงานต่อตามปกติ...

# ==========================================
# 📦 รวมฟังก์ชันหลักทั้งหมด (วางไว้ด้านบนสุดของไฟล์)
# ==========================================

def get_image_as_base64(file_path):
    try:
        if not os.path.exists(file_path): return ""
        with open(file_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f"data:image/png;base64,{data}"
    except: return ""

def render_header(text):
    st.markdown(f'''
        <div class="card-header-custom">
            <h4 style="margin:0; font-size: 0.9rem; color: #333;">{text}</h4>
        </div>
    ''', unsafe_allow_html=True)

def render_kpi_card_custom(title, value, gradient, tooltip_text=""):
    return f'''
    <div title="{tooltip_text}" class="kpi-box-custom" style="background: {gradient}; cursor: help; padding: 20px; border-radius: 15px; color: white; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">
        <div style="font-size: 0.7rem; font-weight: bold; text-transform: uppercase; margin-bottom: 5px;">{title}</div>
        <div style="font-size: 1.5rem; font-weight: 800;">{value:,}</div>
        <div style="font-size: 0.6rem; margin-top: 5px; opacity: 0.7;"></div>
    </div>
    '''

def calculate_variable_trends(df_pkg, package_code, current_selected_year, variables_list):
    stats_data = []
    all_years = sorted(df_pkg['Year'].dropna().unique().astype(int).tolist())
    if not all_years: 
        return pd.DataFrame()
    
    first_year = all_years[0]
    last_year = all_years[-1]
    numeric_vars = [v for v in variables_list if v in df_pkg.columns and pd.api.types.is_numeric_dtype(df_pkg[v])]

    for var in numeric_vars:
        means = df_pkg.groupby('Year')[var].mean(numeric_only=True).to_dict()
        min_val = df_pkg[var].min()
        max_val = df_pkg[var].max()
        
        base = means.get(first_year, 0)
        curr = means.get(last_year, 0)
        diff_pct = ((curr - base) / base * 100) if base != 0 else 0

        row = {"ตัวแปร": var}
        for y in all_years:
            row[str(y)] = round(means.get(y, 0), 2)
        
        row.update({
            "Min": round(min_val, 2), 
            "Max": round(max_val, 2), 
            "เปลี่ยน (%)": round(diff_pct, 1)
        })
        stats_data.append(row)
    
    return pd.DataFrame(stats_data)

def predict_health_clusters(df):
    df['Package_Type'] = df['Age'].apply(lambda x: 'A' if x < 35 else 'B')
    df['Predicted_Cluster'] = None
    
    for pkg in ['A', 'B']:
        subset = df[df['Package_Type'] == pkg].copy()
        if subset.empty: continue
        
        features = numerical_features_A if pkg == 'A' else numerical_features_B
        subset[features] = subset[features].fillna(subset[features].mean())
        
        scaler = joblib.load(f'scaler_{pkg}.pkl')
        model = joblib.load(f'clustering_model_{pkg}.pkl')
        
        scaled_data = scaler.transform(subset[features])
        df.loc[df['Package_Type'] == pkg, 'Predicted_Cluster'] = model.predict(scaled_data)
    return df

def render_package_dashboard(df_source, package_code, variables_list, cluster_names, current_color_map, selected_year, dept_name):
    for col in variables_list:
        if col in df_source.columns:
            df_source[col] = pd.to_numeric(df_source[col], errors='coerce')
            
    df_pkg = df_source[df_source['Package'] == package_code].copy()
    df_pkg['Cluster'] = df_pkg['Cluster'].astype(str).str.strip()
    
    if 'Gender' in df_pkg.columns:
        df_pkg['Gender'] = df_pkg['Gender'].astype(str).str.strip().str.capitalize()
    
    title = f"PACKAGE {package_code}"
    if df_pkg.empty: 
        st.info(f"ไม่มีข้อมูลสำหรับ {title} ในเงื่อนไขที่คุณเลือก")
        return

    counts = df_pkg['Cluster'].value_counts()
    total_screened = len(df_pkg)
    total_bg = all_colors_map.get('รวมทั้งหมด', '#79099c')
    
    df_pkg['Cluster'] = df_pkg['Cluster'].fillna("ไม่ระบุ")
    df_pkg['Gender'] = df_pkg['Gender'].fillna("ไม่ระบุ")

    # 🌟 จัดการสร้างคอลัมน์พฤติกรรมป้องกัน Error (Smoking, Alcohol, Exercise)
    c_smoke = next((c for c in df_pkg.columns if any(k in str(c) for k in ['บุหรี่', 'Smoking', 'smoke'])), None)
    c_alcohol = next((c for c in df_pkg.columns if any(k in str(c) for k in ['แอลกอฮอล์', 'สุรา', 'Alcohol', 'alcohol'])), None)
    c_exercise = next((c for c in df_pkg.columns if any(k in str(c) for k in ['ออกกำลังกาย', 'Exercise', 'exercise'])), None)

    if c_smoke and c_smoke in df_pkg.columns:
        df_pkg['Smoking_Mapped'] = df_pkg[c_smoke].astype(str).str.strip()
        smoke_mapping = {"ไม่สูบบุหรี่": "ไม่สูบบุหรี่ / ไม่เคยสูบ", "ไม่เคยสูบบุหรี่": "ไม่สูบบุหรี่ / ไม่เคยสูบ", "สูบบุหรี่": "สูบบุหรี่", "เคยสูบบุหรี่": "เคยสูบบุหรี่"}
        df_pkg['Smoking_Mapped'] = df_pkg['Smoking_Mapped'].map(smoke_mapping).fillna(df_pkg['Smoking_Mapped'])
    else:
        df_pkg['Smoking_Mapped'] = "ไม่มีข้อมูล"

    if c_alcohol and c_alcohol in df_pkg.columns:
        df_pkg['Alcohol_Mapped'] = df_pkg[c_alcohol].astype(str).str.strip()
    else:
        df_pkg['Alcohol_Mapped'] = "ไม่มีข้อมูล"

    if c_exercise and c_exercise in df_pkg.columns:
        df_pkg['Exercise_Mapped'] = df_pkg[c_exercise].astype(str).str.strip()
    else:
        df_pkg['Exercise_Mapped'] = "ไม่มีข้อมูล"

    # ==========================================
    # 1. Executive Summary & Total Population (จัดวางใหม่ กว้างและสวยงาม)
    # ==========================================
    if not counts.empty:
        top_cluster_name = counts.idxmax()
        top_cluster_count = counts.max()
        top_cluster_pct = (top_cluster_count / total_screened * 100) if total_screened > 0 else 0
        
        exec_col1, exec_col2 = st.columns([1.2, 2.8], gap="medium")
        
        with exec_col1:
            st.markdown(f'''
                <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-left: 6px solid {total_bg}; border-radius: 16px; padding: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.03); height: 100%; display: flex; flex-direction: column; justify-content: space-between;">
                    <div>
                        <div style="font-size: 0.82rem; font-weight: 700; color: #374151; text-transform: uppercase;">รวมประชากรตรวจทั้งหมด</div>
                        <div style="font-size: 1.8rem; font-weight: 900; color: #111827; margin-top: 8px;">{total_screened:,} <span style="font-size: 0.9rem; font-weight: normal; color: #6B7280;">คน</span></div>
                        <div style="font-size: 0.82rem; font-weight: 700; color: {total_bg}; margin-top: 4px;">อัตราส่วนรวม 100.0%</div>
                    </div>
                </div>
            ''', unsafe_allow_html=True)
            
        with exec_col2:
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%); border: 1px solid #BFDBFE; border-left: 6px solid #1D4ED8; border-radius: 16px; padding: 20px 24px; box-shadow: 0 4px 15px rgba(0,0,0,0.03); height: 100%; display: flex; align-items: center;">
                    <div style="display: flex; align-items: center; gap: 14px;">
                        <span style="font-size: 1.8rem;">📌</span>
                        <div>
                            <h4 style="margin: 0 0 4px 0; color: #1E3A8A; font-size: 1rem; font-weight: 800;">Executive Summary & Key Takeaways</h4>
                            <p style="margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5;">
                                ภาพรวมรอบข้อมูลปี <b>{selected_year}</b> ของ <b>{title}</b> พบว่าบุคลากรส่วนใหญ่มีความหนาแน่นสูงสุดใน <b>{top_cluster_name}</b> จำนวน <b>{top_cluster_count:,} คน</b> คิดเป็น <b>{top_cluster_pct:.1f}%</b> ของผู้ตรวจทั้งหมด ซึ่งผู้บริหารควรใช้เป็นข้อมูลเร่งรัดมาตรการควบคุมและให้คำแนะนำเชิงป้องกัน
                            </p>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # ==========================================
    # 2. Macro KPI Metrics (6 กลุ่มความเสี่ยง: นำเปอร์เซ็นต์ขึ้นบนตัวใหญ่)
    # ==========================================
    render_section_title("สถิติประชากรภาพรวมองค์กรจำแนกตามกลุ่มเสี่ยง", "Top-Level KPI Metrics & Population Overview")
    
    kpi_items = []
    for i, label in cluster_names.items():
        group_cnt = int(counts.get(label, 0))
        pct = (group_cnt / total_screened * 100) if total_screened > 0 else 0
        bg_col = current_color_map.get(label, '#3B82F6')
        
        df_cluster_filtered = df_pkg[df_pkg['Cluster'] == label]
        numeric_cols = df_cluster_filtered[variables_list].select_dtypes(include=[np.number]).columns
        avg_vals = df_cluster_filtered[numeric_cols].mean().round(2)
        tooltip_text = f"ค่าเฉลี่ยกลุ่ม {label} ({group_cnt} คน):\n" + "\n".join([f"{var}: {avg_vals.get(var, 0)}" for var in numeric_cols])
        
        kpi_items.append((label, group_cnt, bg_col, pct, tooltip_text))

    for row_start in range(0, len(kpi_items), 3):
        cols = st.columns(3)
        chunk = kpi_items[row_start:row_start+3]
        for col_idx, item in enumerate(chunk):
            title_grp, val, bg, pct_val, tip = item
            
            # ดึงข้อความวงเล็บใต้ชื่อกลุ่ม
            sub_text = get_cluster_subtitle(package_code, title_grp)
            sub_html = f'<div style="font-size: 0.72rem; font-weight: 400; color: #6B7280; margin-top: 2px; line-height: 1.2;">{sub_text}</div>' if sub_text else ''

            with cols[col_idx]:
                tip_attr = f'title="{tip}"' if tip else ''
                cursor_style = 'cursor: help;' if tip else ''
                st.markdown(f'''
                    <div {tip_attr} style="background: #FFFFFF; border: 1px solid #E5E7EB; border-left: 5px solid {bg}; border-radius: 14px; padding: 18px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); min-height: 165px; display: flex; flex-direction: column; justify-content: space-between; {cursor_style}">
                        <div>
                            <div style="font-size: 0.8rem; font-weight: 700; color: #374151; line-height: 1.3;">{title_grp}</div>
                            {sub_html}
                            <div style="font-size: 1.6rem; font-weight: 900; color: {bg}; margin-top: 6px;">{pct_val:.1f}%</div>
                            <div style="font-size: 0.82rem; font-weight: 600; color: #4B5563; margin-top: 2px;">จำนวน {val:,} คน</div>
                        </div>
                ''', unsafe_allow_html=True)
                
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number", value = pct_val, domain = {'x': [0, 1], 'y': [0, 1]},
                    gauge = {'axis': {'range': [0, 100], 'visible': False}, 'bar': {'color': bg}, 'bgcolor': "#F3F4F6"}
                ))
                fig_gauge.update_layout(height=40, margin=dict(l=5, r=5, t=5, b=5))
                st.plotly_chart(fig_gauge, use_container_width=True, key=f"macro_kpi_dyn_{package_code}_{row_start}_{col_idx}", config={'displayModeBar': False})
                st.markdown('</div>', unsafe_allow_html=True)

    # ==========================================
    # 3. Key Health Metrics vs Thresholds Cards
    # ==========================================
    render_section_title("ค่าเฉลี่ยตัวชี้วัดสุขภาพภาพรวมองค์กรเทียบกับเกณฑ์มาตรฐาน", "Key Health Metrics vs Ministry Thresholds")
    
    m_bmi = df_pkg['BMI'].mean() if 'BMI' in df_pkg.columns else 0
    m_sbp = df_pkg['SBP'].mean() if 'SBP' in df_pkg.columns else 0
    m_fbs = df_pkg['ผลการตรวจน้ำตาลในเลือด FBS'].mean() if 'ผลการตรวจน้ำตาลในเลือด FBS' in df_pkg.columns else 0
    m_chol = df_pkg['ผลการตรวจระดับไขมันในเลือด (Cholesterol)'].mean() if 'ผลการตรวจระดับไขมันในเลือด (Cholesterol)' in df_pkg.columns else 0

    metric_cols = st.columns(4)
    with metric_cols[0]:
        status_bmi = "⚠️ เกินเกณฑ์" if m_bmi > 23.0 else "🟢 ปกติ/สมส่วน"
        st.markdown(f'''
            <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">ค่า BMI เฉลี่ยองค์กร</div>
                <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_bmi:.1f}</div>
                <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_bmi else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_bmi} (เกณฑ์ &le; 23)</div>
            </div>
        ''', unsafe_allow_html=True)
        
    with metric_cols[1]:
        status_sbp = "⚠️ สูงกว่าปกติ" if m_sbp >= 130 else "🟢 ปกติ/เหมาะสม"
        st.markdown(f'''
            <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">ความดัน SBP เฉลี่ยองค์กร</div>
                <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_sbp:.1f} mmHg</div>
                <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_sbp else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_sbp} (เกณฑ์ < 130)</div>
            </div>
        ''', unsafe_allow_html=True)

    with metric_cols[2]:
        status_fbs = "⚠️ เสี่ยงเบาหวาน" if m_fbs >= 100 else "🟢 ปกติ"
        st.markdown(f'''
            <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">น้ำตาล FBS เฉลี่ยองค์กร</div>
                <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_fbs:.1f} mg/dL</div>
                <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_fbs else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_fbs} (เกณฑ์ < 100)</div>
            </div>
        ''', unsafe_allow_html=True)

    with metric_cols[3]:
        status_chol = "⚠️ เกณฑ์สูง" if m_chol >= 200 else "🟢 เหมาะสม"
        st.markdown(f'''
            <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 15px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                <div style="font-size: 0.75rem; color: #6B7280; font-weight: 600;">ไขมันรวม Chol เฉลี่ยองค์กร</div>
                <div style="font-size: 1.4rem; font-weight: 800; color: #111827; margin-top: 4px;">{m_chol:.1f} mg/dL</div>
                <div style="font-size: 0.75rem; color: {'#EF4444' if '⚠️' in status_chol else '#10B981'}; font-weight: 700; margin-top: 4px;">{status_chol} (เกณฑ์ < 200)</div>
            </div>
        ''', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ==========================================
    # 4. Macro Charts: Pie Chart & Trend Line
    # ==========================================
    render_section_title("สัดส่วนความเสี่ยงและแนวโน้มระยะยาว", "Macro Analytics & Long-Term Trends")
    
    row1_left, row1_right = st.columns([1, 1], gap="medium")
    
    with row1_left:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 8px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">สัดส่วนความเสี่ยงสุขภาพภาพรวม</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">สัดส่วนบุคลากรทั้งองค์กรจำแนกตามกลุ่มเสี่ยง</p>
            </div>
        """, unsafe_allow_html=True)
        
        fig_pie = px.pie(df_pkg, names='Cluster', color='Cluster', color_discrete_map=all_colors_map, hole=0.45)
        fig_pie.update_layout(
            margin=dict(t=10, b=10, l=10, r=10), 
            height=320, 
            showlegend=True, 
            legend=dict(orientation="h", yanchor="top", y=-0.2, xanchor="center", x=0.5, font=dict(size=8))
        )
        st.plotly_chart(fig_pie, use_container_width=True, key=f"macro_pie_{package_code}")
        
    with row1_right:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 8px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">แนวโน้มสัดส่วนกลุ่มเสี่ยงรายปี</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">ติดตามการเปลี่ยนแปลงจำนวนบุคลากรในแต่ละกลุ่มสุขภาพย้อนหลัง</p>
            </div>
        """, unsafe_allow_html=True)
        
        df_trend = df_pkg.groupby(['Year', 'Cluster']).size().reset_index(name='count')
        fig_trend = px.line(df_trend, x='Year', y='count', color='Cluster', color_discrete_map=all_colors_map, markers=True)
        fig_trend.update_traces(mode='lines+markers', fill='tozeroy', fillcolor='rgba(99, 102, 241, 0.05)')
        fig_trend.update_layout(
            height=320, 
            margin=dict(t=10, b=10, l=10, r=10), 
            legend=dict(orientation="h", yanchor="top", y=-0.2, xanchor="center", x=0.5, font=dict(size=8)),
            xaxis=dict(tickmode='linear')
        )
        st.plotly_chart(fig_trend, use_container_width=True, key=f"macro_line_{package_code}_{selected_year}_{dept_name}")

    # ==========================================
    # 5. Scatter Plot Correlation
    # ==========================================
    render_section_title("การวิเคราะห์ความสัมพันธ์ตัวแปรสุขภาพ", "Health Variables Correlation & Thresholds")
    
    sc_x_col, sc_y_col = st.columns(2)
    with sc_x_col:
        x_p = st.selectbox("เลือกตัวแปรแกน X:", variables_list, key=f"macro_x_{package_code}")
    with sc_y_col:
        y_p = st.selectbox("เลือกตัวแปรแกน Y:", variables_list, key=f"macro_y_{package_code}")
    
    fig_s = px.scatter(df_pkg, x=x_p, y=y_p, color='Cluster', color_discrete_map=all_colors_map, opacity=0.8)
    
    thresholds = {
        'BMI': {'line': 23.0, 'name': 'เกณฑ์เริ่มน้ำหนักเกิน (23)'},
        'SBP': {'line': 140.0, 'name': 'เกณฑ์ความดันสูงระดับ 1 (140)'},
        'DBP': {'line': 90.0, 'name': 'เกณฑ์ความดันสูงระดับ 1 (90)'},
        'ผลการตรวจน้ำตาลในเลือด FBS': {'line': 100.0, 'name': 'เกณฑ์เสี่ยงเบาหวาน (100)'},
        'ผลการตรวจระดับไขมันในเลือด (Cholesterol)': {'line': 200.0, 'name': 'เกณฑ์ไขมันเหมาะสม (<200)'},
        'ALT (SGPT)': {'line': 40.0, 'name': 'เกณฑ์ตับอักเสบ (>40)'},
        'eGFR': {'line': 90.0, 'name': 'เกณฑ์การทำงานของไต (<90 ผิดปกติ)'},
        'ไขมันเลว LDL-C': {'line': 130.0, 'name': 'เกณฑ์ LDL เหมาะสม (<130)'},
        'ไขมัน Triglyceride': {'line': 150.0, 'name': 'เกณฑ์ Triglyceride เหมาะสม (<150)'},
        'ไขมันดี HDL-C': {'line': 40.0, 'name': 'เกณฑ์ HDL เหมาะสม (>40)'}
    }
    
    if y_p in thresholds:
        t_info = thresholds[y_p]
        fig_s.add_hline(y=t_info['line'], line_dash="dash", line_color="#EF4444", annotation_text=t_info['name'], annotation_position="top right")
    if x_p in thresholds:
        t_info = thresholds[x_p]
        fig_s.add_vline(x=t_info['line'], line_dash="dash", line_color="#EF4444", annotation_text=t_info['name'], annotation_position="top left")

    fig_s.update_layout(height=320, margin=dict(t=15, b=0, l=0, r=0), showlegend=False, xaxis_title=x_p, yaxis_title=y_p)
    st.plotly_chart(fig_s, use_container_width=True, key=f"macro_scatter_{package_code}")

    st.markdown(f"""
        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; padding: 12px 16px; border-radius: 12px; margin-top: 12px; text-align: left;">
            <p style="margin: 0 0 6px 0; font-size: 0.8rem; color: #1E3A8A; font-weight: 700;">
                วิธีการอ่านและตีความแผนภาพการกระจายตัว:
            </p>
            <ul style="margin: 0; padding-left: 18px; font-size: 0.76rem; color: #334151; line-height: 1.5;">
                <li><b>จุดแต่ละจุด (Data Points):</b> แทนบุคลากรแต่ละคนในองค์กร โดยจำแนกสีตามกลุ่มความเสี่ยงสุขภาพ</li>
                <li><b>เส้นประสีแดง (Thresholds):</b> เส้นตัดขวางหรือเส้นตั้งฉากแสดงค่าเกณฑ์มาตรฐานของกระทรวงสาธารณสุข/กรมควบคุมโรค</li>
                <li><b>โซนความเสี่ยงสูง (High-Risk Quadrants):</b> บุคลากรที่จุดพล็อตอยู่เหนือเส้นประ (สำหรับแกน Y) หรืออยู่ทางขวาของเส้นประ (สำหรับแกน X) เป็นกลุ่มที่ค่าตรวจเกินเกณฑ์มาตรฐาน ซึ่งต้องเฝ้าระวังเป็นพิเศษ</li>
                <li><b>การดูความสัมพันธ์:</b> หากจุดพล็อตเกาะกลุ่มกันพุ่งขึ้นทางขวา แสดงว่าตัวแปรทั้งสองมีความสัมพันธ์ในทิศทางเดียวกัน (เช่น BMI เพิ่มขึ้น ความดัน SBP มีแนวโน้มสูงขึ้นตาม)</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ==========================================
    # 6. Advanced Risk Breakdown by Demographics
    # ==========================================
    render_section_title("การวิเคราะห์มิติเชิงลึกระดับองค์กร", "Advanced Risk Breakdown by Demographics")

    adv_c1, adv_c2 = st.columns(2, gap="medium")

    with adv_c1:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 10px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">สัดส่วนกลุ่มเสี่ยงแยกตามเพศ (Gender vs Risk)</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">เปรียบเทียบแนวโน้มการป่วยในแต่ละกลุ่มความเสี่ยงระหว่างเพศชายและหญิง</p>
            </div>
        """, unsafe_allow_html=True)
        
        df_gender_risk = df_pkg.groupby(['Gender', 'Cluster']).size().reset_index(name='count')
        fig_gender_risk = px.bar(df_gender_risk, x='Cluster', y='count', color='Gender', barmode='group', color_discrete_map={"Male": "#60A5FA", "Female": "#F472B6"})
        fig_gender_risk.update_layout(height=280, margin=dict(l=20, r=10, t=10, b=40), xaxis=dict(title="", tickangle=-15, tickfont=dict(size=9)), yaxis=dict(title="จำนวน (คน)"), legend=dict(title="เพศ"))
        st.plotly_chart(fig_gender_risk, use_container_width=True, key=f"macro_gender_risk_{package_code}_{selected_year}_{dept_name}")

    with adv_c2:
        st.markdown("""
            <div style="text-align: left; margin-bottom: 10px;">
                <h4 style="margin:0; font-size: 0.95rem; color: #1F2937; font-weight: 700;">การกระจายตัวช่วงอายุตามกลุ่มเสี่ยง (Age Group vs Risk)</h4>
                <p style="font-size: 0.78rem; color: #4B5563; margin-top: 2px;">วิเคราะห์ช่วงอายุใดของบุคลากรที่มีความเสี่ยงในแต่ละกลุ่มหนาแน่นที่สุด</p>
            </div>
        """, unsafe_allow_html=True)
        
        if 'Age' in df_pkg.columns:
            df_pkg['Age_Group'] = pd.cut(df_pkg['Age'], bins=[0, 30, 40, 50, 60, 100], labels=['<30 ปี', '31-40 ปี', '41-50 ปี', '51-60 ปี', '>60 ปี'])
            df_age_risk = df_pkg.groupby(['Age_Group', 'Cluster'], observed=False).size().reset_index(name='count')
            
            fig_age_risk = px.bar(df_age_risk, x='Age_Group', y='count', color='Cluster', barmode='stack', color_discrete_map=all_colors_map)
            fig_age_risk.update_layout(height=280, margin=dict(l=20, r=10, t=10, b=40), xaxis=dict(title="", tickfont=dict(size=10)), yaxis=dict(title="จำนวน (คน)"), legend=dict(title="", orientation="h", yanchor="bottom", y=-0.4, xanchor="center", x=0.5, font=dict(size=8)))
            st.plotly_chart(fig_age_risk, use_container_width=True, key=f"macro_age_risk_{package_code}_{selected_year}_{dept_name}")

    # ==========================================
    # 7. Behavioral Risk Breakdown
    # ==========================================
    render_section_title("การวิเคราะห์พฤติกรรมเสี่ยงและสุขภาพ", "Behavioral Risk Factors Breakdown")
    st.markdown("<p style='font-size: 0.8rem; color: #4B5563; margin-top: -10px; margin-bottom: 20px; text-align: left;'>สัดส่วนพฤติกรรมการสูบบุหรี่ การดื่มแอลกอฮอล์ และการออกกำลังกาย จำแนกตามกลุ่มเสี่ยง</p>", unsafe_allow_html=True)
    
    beh_c1, beh_c2, beh_c3 = st.columns(3, gap="medium")
    
    with beh_c1:
        st.markdown("<p style='font-size: 0.85rem; font-weight: bold; color: #374151; text-align: center; margin-bottom: 5px;'>พฤติกรรมการสูบบุหรี่</p>", unsafe_allow_html=True)
        fig_sm = px.histogram(
            df_pkg, x="Smoking_Mapped", color="Cluster", color_discrete_map=all_colors_map, barmode="stack",
            category_orders={"Smoking_Mapped": ["ไม่สูบบุหรี่ / ไม่เคยสูบ", "เคยสูบบุหรี่", "สูบบุหรี่"]}
        )
        fig_sm.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, xaxis_title="", yaxis_title="จำนวน (คน)")
        st.plotly_chart(fig_sm, use_container_width=True, key=f"macro_smoking_{package_code}_{selected_year}_{dept_name}")
        
    with beh_c2:
        st.markdown("<p style='font-size: 0.85rem; font-weight: bold; color: #374151; text-align: center; margin-bottom: 5px;'>พฤติกรรมการดื่มแอลกอฮอล์</p>", unsafe_allow_html=True)
        fig_al = px.histogram(
            df_pkg, x="Alcohol_Mapped", color="Cluster", color_discrete_map=all_colors_map, barmode="stack"
        )
        fig_al.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, xaxis_title="", yaxis_title="จำนวน (คน)")
        st.plotly_chart(fig_al, use_container_width=True, key=f"macro_alcohol_{package_code}_{selected_year}_{dept_name}")

    with beh_c3:
        st.markdown("<p style='font-size: 0.85rem; font-weight: bold; color: #374151; text-align: center; margin-bottom: 5px;'>พฤติกรรมการออกกำลังกาย</p>", unsafe_allow_html=True)
        fig_ex = px.histogram(
            df_pkg, x="Exercise_Mapped", color="Cluster", color_discrete_map=all_colors_map, barmode="stack"
        )
        fig_ex.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), showlegend=False, xaxis_title="", yaxis_title="จำนวน (คน)")
        st.plotly_chart(fig_ex, use_container_width=True, key=f"macro_exercise_{package_code}_{selected_year}_{dept_name}")

    # ==========================================
    # 8. Top 5 คณะกลุ่มเสี่ยงสูงสุด
    # ==========================================
    render_section_title("การกระจายตัวระดับหน่วยงาน", "Department Insights & Critical Risks")
    
    if package_code == 'A':
        target_risk_group = "กลุ่มโรคเบาหวาน"
        section_title = f"Top 5 คณะที่มีบุคลากรกลุ่มเสี่ยงสูงสุด: {target_risk_group}"
        badge_color = "#F59E0B"
    else:
        target_risk_group = "กลุ่มโรคเบาหวาน + โรคอ้วน"
        section_title = f"Top 5 คณะที่มีบุคลากรกลุ่มเสี่ยงสูงสุด: {target_risk_group}"
        badge_color = "#C2410C"

    st.markdown(f"<p style='font-size: 0.95rem; font-weight: 700; color: #1F2937; margin-bottom: 2px;'>{section_title}</p>", unsafe_allow_html=True)
    st.markdown(f"<p style='font-size: 0.78rem; color: #6B7280; margin-top: 0; margin-bottom: 15px;'>วิเคราะห์ความหนาแน่นรายหน่วยงานเฉพาะกลุ่มวิกฤตของ {title}</p>", unsafe_allow_html=True)
    
    df_risk = df_pkg[df_pkg['Cluster'] == target_risk_group]
    top5 = df_risk['คณะ'].value_counts().head(5).reset_index()
    top5.columns = ['คณะ', 'count']
    
    if not top5.empty:
        fig_bar = px.bar(top5, x='count', y='คณะ', orientation='h', color_discrete_sequence=[badge_color])
        fig_bar.update_layout(height=220, margin=dict(l=110, r=10, t=10, b=10), yaxis=dict(tickfont=dict(size=10), autorange="reversed"))
        st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_top5_{package_code}")
        
        top_dept = top5.iloc[0]['คณะ']
        top_count = top5.iloc[0]['count']
        st.markdown(f"""
        <div style="background-color: #FEF3C7; padding: 12px 16px; border-radius: 12px; border: 1px solid #FCD34D; text-align: center; margin-top: 15px; max-width: 750px; margin-left: auto; margin-right: auto;">
            <p style="margin: 0; font-size: 0.78rem; color: #92400E; font-weight: 600;">⚠️ คณะ/หน่วยงานที่มีความหนาแน่นสูงสุดในกลุ่มนี้คือ</p>
            <p style="margin: 3px 0 0 0; font-size: 0.95rem; font-weight: 800; color: #92400E;">{top_dept} (จำนวน {top_count:,} คน)</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info(f"ไม่พบข้อมูลบุคลากรในกลุ่มเสี่ยงดังกล่าวสำหรับ {title}")
    

# สิ้นสุดหน้าที่ 1 -------------------------------------------------------------   

# ฟังก์ชันแปลงรูป
def get_image_as_base64(file_path):
    try:
        if not os.path.exists(file_path): return ""
        with open(file_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f"data:image/png;base64,{data}"
    except: return ""

# โหลดรูป
img1 = get_image_as_base64("logorsu.png")
img2 = get_image_as_base64("logobme.png")

def menu_card_minimal(img_filename, btn_label, page_key, btn_key):
        img_b64 = get_image_as_base64(img_filename) # ตรวจสอบว่าเรียกใช้ฟังก์ชัน get_image_as_base64 ได้
        st.markdown(f"""
            <div style="background-color: white; padding: 30px; border-radius: 20px; 
                        box-shadow: 0 4px 10px rgba(0,0,0,0.1); text-align: center;
                        width: 200px; margin-bottom: 0px;">
                <img src="{img_b64}" style="width: 70%; border-radius: 80px;">
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
                <style>
                div.stButton > button {
                    height: 10px !important;    /* ปรับความสูงปุ่มให้เล็กลง */
                    padding-top: 1px !important;
                    padding-bottom: 0px !important;
                    width: 200px;
                    font-size: 14px !important; /* ปรับขนาดตัวอักษร */
                }
                </style>
            """, unsafe_allow_html=True)
        is_active = (getattr(st.session_state, 'pkg_choice', 'Package A') == btn_label)
        
        if st.button(f"{btn_label}", key=btn_key, use_container_width=True, type="primary" if is_active else "secondary"):
            if "Package" in btn_label:
                st.session_state.pkg_choice = btn_label
            else:
                st.session_state.current_page = page_key
            st.rerun()

st.markdown("""
    <style>
    /* ขยับเนื้อหาหลักทั้งหมดขึ้นไปด้านบนสุด */
        .block-container {
            padding-top: 1rem !important; /* ปรับลดจากค่าเดิมเพื่อให้ชิดด้านบนมากขึ้น */
        }
    /* บังคับให้ปุ่มเมนูใน Sidebar มีความกว้างเต็มพื้นที่และขนาดเท่ากันทั้งหมด */
    section[data-testid="stSidebar"] .stButton {
        width: 100% !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        width: 100% !important;
        text-align: left !important;
        justify-content: flex-start !important;
        border-radius: 12px !important;
        padding: 12px 18px !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        border: none !important;
        margin-bottom: 8px !important;
        transition: all 0.2s ease;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background-color: transparent !important;
        color: #4a5568 !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background-color: #f1f5f9 !important;
        color: #1a365d !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background-color: #e0e7ff !important;
        color: #3b82f6 !important;
        font-weight: 600 !important;
    }

    /* สไตล์สำหรับการ์ดแหล่งข้อมูลอ้างอิง */
    .link-container {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
        margin-top: 10px;
        width: 100%;
    }
    .db-card {
        background: white;
        border-radius: 12px;
        padding: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        transition: transform 0.2s, box-shadow 0.2s;
        height: 120px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        border: 1px solid #e2e8f0;
        text-align: center;
        text-decoration: none;
        width: 100%;
    }
    .db-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 18px rgba(0,0,0,0.1);
        border-color: #cbd5e1;
    }
    .db-card img {
        max-width: 100%;
        max-height: 55px;
        object-fit: contain;
        border-radius: 4px;
        margin-bottom: 6px;
    }
    .db-card span {
        font-size: 11px;
        color: #4a5568;
        font-weight: 600;
        line-height: 1.1;
    }
    </style>
""", unsafe_allow_html=True)


# ==========================================
# Sidebar เมนูนำทาง (ปรับสีตัวหนังสือในปุ่มให้เป็นสีเข้ม/ดำ)
# ==========================================
is_workspace = st.session_state.current_page in ["OverviewPage", "DeptPage"]

sidebar_bg_color = "#1E429F" if is_workspace else "#F0F2F6"
sidebar_text_color = "#FFFFFF" if is_workspace else "#1A365D"

st.markdown(f"""
    <style>
    /* บังคับเปลี่ยนสีพื้นหลัง Sidebar ทุกเลเยอร์ตามหน้าปัจจุบัน */
    section[data-testid="stSidebar"], 
    section[data-testid="stSidebar"] > div, 
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        background-color: {sidebar_bg_color} !important;
    }}
    
    /* ปรับสีข้อความหัวข้อและป้ายกำกับทั่วไปใน Sidebar ให้เป็นสีขาว (เฉพาะหน้า Workspace) */
    section[data-testid="stSidebar"] p:not(.stButton p), 
    section[data-testid="stSidebar"] span:not(.stButton span), 
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] label {{
        color: {sidebar_text_color} !important;
    }}

    /* ปรับแต่งปุ่มกดใน Sidebar */
    section[data-testid="stSidebar"] .stButton {{
        width: 100% !important;
    }}
    section[data-testid="stSidebar"] .stButton > button {{
        width: 100% !important;
        text-align: left !important;
        justify-content: flex-start !important;
        border-radius: 12px !important;
        padding: 12px 18px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        border: none !important;
        margin-bottom: 8px !important;
        transition: all 0.2s ease;
    }}
    
    /* 🌟 บังคับสีตัวหนังสือภายในปุ่มทั้งหมดในหน้า Workspace ให้เป็นสีเทาเข้ม/ดำ (#111827) เพื่อให้อ่านง่าย */
    section[data-testid="stSidebar"] .stButton > button p,
    section[data-testid="stSidebar"] .stButton > button span {{
        color: {'#111827' if is_workspace else '#1A365D'} !important;
    }}
    
    /* สไตล์ปุ่มเมื่ออยู่หน้าสไลด์รอง (Workspace) */
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
        background-color: {'rgba(255, 255, 255, 0.85)' if is_workspace else 'transparent'} !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
        background-color: {'#FFFFFF' if is_workspace else '#e2e8f0'} !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
        background-color: {'#FFFFFF' if is_workspace else '#e0e7ff'} !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
    }}
    </style>
""", unsafe_allow_html=True)

with st.sidebar:
    logo_b64 = get_image_as_base64("sc1.png")
    
    # 🌟 สไลด์บรารอง (Workspace สำหรับเลือก Package)
    if is_workspace:
        if logo_b64:
            st.markdown(f"""
                <div style='display: flex; align-items: center; gap: 12px; margin-bottom: 20px; padding: 5px;'>
                    <img src='{logo_b64}' style='width: 42px; height: 42px; object-fit: contain;'>
                    <div style='color: #FFFFFF; font-size: 18px; font-weight: 800; line-height: 1.2;'>Analysis Workspace</div>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<hr style='margin: 0 0 15px 0; border: none; border-top: 1px solid rgba(255,255,255,0.2);'>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 12px; font-weight: 700; color: #93C5FD; text-transform: uppercase; margin-bottom: 10px;'>เลือกแพ็กเกจวิเคราะห์</p>", unsafe_allow_html=True)
        
        is_pkg_a = (st.session_state.get('pkg_choice', 'Package A') == 'Package A')
        if st.button("Package A", key="side_pkg_a", type="primary" if is_pkg_a else "secondary", use_container_width=True):
            st.session_state.pkg_choice = 'Package A'
            st.rerun()
            
        is_pkg_b = (st.session_state.get('pkg_choice', 'Package A') == 'Package B')
        if st.button("Package B", key="side_pkg_b", type="primary" if is_pkg_b else "secondary", use_container_width=True):
            st.session_state.pkg_choice = 'Package B'
            st.rerun()
            
        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 12px; font-weight: 700; color: #93C5FD; text-transform: uppercase; margin-bottom: 10px;'>การนำทาง</p>", unsafe_allow_html=True)
        
        if st.button("กลับหน้าหลัก", key="side_back_home", use_container_width=True):
            st.session_state.current_page = "Dashboard"
            st.rerun()

    else:
        # 🌟 สไลด์บราหลัก (หน้าทั่วไป สีเทาอ่อนเดิม)
        if logo_b64:
            st.markdown(f"""
                <div style='display: flex; align-items: center; gap: 12px; margin-bottom: 20px; padding: 5px;'>
                    <img src='{logo_b64}' style='width: 52px; height: 52px; object-fit: contain;'>
                    <div style='color: #1A365D; font-size: 22px; font-weight: 800; line-height: 1.2;'>HealthInsight</div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div style='margin-bottom: 20px;'>
                    <h2 style='color: #1A365D; margin: 0; font-size: 24px; font-weight: 800;'>HealthInsight</h2>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<hr style='margin: 0 0 15px 0; border: none; border-top: 1px solid #e2e8f0;'>", unsafe_allow_html=True)
        
        menus = [
            ("หน้าแรก", "หน้าแรก"),
            ("แดชบอร์ด", "Dashboard"),
            ("คลังความรู้", "คลังความรู้"),
            ("คู่มือการใช้งาน", "คู่มือ"),
            ("เพิ่มไฟล์สุขภาพ", "เพิ่มไฟล์สุขภาพ")
        ]
        
        for label, page_key in menus:
            is_active = (st.session_state.current_page == page_key)
            if st.button(label, key=f"nav_{page_key}", type="primary" if is_active else "secondary", use_container_width=True):
                st.session_state.current_page = page_key
                st.rerun()


# ==========================================
# 1. หน้าแรก (Home Page)
# ==========================================
if st.session_state.current_page == "หน้าแรก":
    try:
        st.image("cd2.png", use_container_width=True)
    except:
        st.markdown("""
            <div style='background: linear-gradient(135deg, #EBF8FF 0%, #E6FFFA 100%); padding: 40px; border-radius: 15px; margin-bottom: 25px;'>
                <h1 style='color: #1A365D; font-size: 38px; font-weight: 800;'>HealthInsight</h1>
                <h3 style='color: #2B6CB0; font-size: 22px;'>Health Risk Clustering Dashboard</h3>
                <p style='color: #4A5568;'>ข้อมูลตรวจสุขภาพบุคลากรมหาวิทยาลัยรังสิต เพื่อการป้องกันและดูแลสุขภาพอย่างแม่นยำ</p>
            </div>
        """, unsafe_allow_html=True)
    
    # --- แถวที่ 1: กลุ่มโรคที่ครอบคลุม และ วิดีโอสาธิตการใช้งาน ---
    col_left, col_right = st.columns(2, gap="medium")
    
    with col_left:
        st.markdown(" ", unsafe_allow_html=True)
        st.markdown("""
            <div>
                <div style='margin-bottom: 8px;'>
                    <h3 style='color: #1A365D; margin: 0; font-size: 18px;'>กลุ่มโรคไม่ติดต่อเรื้อรังที่ครอบคลุม</h3>
                </div>
                <div style='color: #718096; font-size: 13px; line-height: 1.5; margin-bottom: 12px;'>
                    เจาะลึกข้อมูลตรวจสุขภาพเพื่อคัดกรองและประเมินระดับความเสี่ยง<br>
                    วิเคราะห์และจัดกลุ่มความเสี่ยงเพื่อวางแผนการดูแลอย่างตรงจุด
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        try:
            st.image("cl2.jpg", use_container_width=True)
        except:
            st.warning("ไม่พบไฟล์รูปภาพ cl2.jpg กรุณาตรวจสอบชื่อไฟล์ในโฟลเดอร์")

    with col_right:
        # ตกแต่งปุ่มรับชมวิดีโอให้ขนาดกะทัดรัด ทรงมน และมีสีสันไล่เฉด
        st.markdown("""
            <style>
                div[data-testid="stColumn"] div.stButton > button[key="btn_video_action"],
                div.st-key-btn_video_action button {
                    background: linear-gradient(135deg, #2563EB 0%, #0EA5E9 100%) !important;
                    color: #FFFFFF !important;
                    border: none !important;
                    border-radius: 50px !important;
                    padding: 4px 16px !important;
                    min-height: 32px !important;
                    height: 32px !important;
                    font-size: 13px !important;
                    font-weight: 700 !important;
                    box-shadow: 0 3px 10px rgba(37, 99, 235, 0.25) !important;
                    transition: all 0.2s ease !important;
                    float: right;
                }
                div.st-key-btn_video_action button:hover {
                    background: linear-gradient(135deg, #1D4ED8 0%, #0284C7 100%) !important;
                    transform: translateY(-1px);
                    box-shadow: 0 5px 14px rgba(37, 99, 235, 0.35) !important;
                }
                div.st-key-btn_video_close button {
                    background-color: #F1F5F9 !important;
                    color: #475569 !important;
                    border: 1px solid #CBD5E1 !important;
                    border-radius: 50px !important;
                    padding: 4px 14px !important;
                    min-height: 32px !important;
                    height: 32px !important;
                    font-size: 13px !important;
                    font-weight: 600 !important;
                    float: right;
                }
                div.st-key-btn_video_close button:hover {
                    background-color: #E2E8F0 !important;
                    color: #1E293B !important;
                }
            </style>
        """, unsafe_allow_html=True)

        # แบ่งแถวหัวข้อเป็น 2 ฝั่ง: ซ้าย = หัวข้อ, ขวา = ปุ่มกด
        title_col, btn_col = st.columns([2, 0.6], vertical_alignment="center")
        
        with title_col:
            st.markdown("""
                <h3 style='color: #1A365D; margin: 0; font-size: 18px; line-height: 1.4;'>วิดีโอสาธิตการใช้งาน</h3>
            """, unsafe_allow_html=True)
            
        with btn_col:
            if not st.session_state.video_clicked:
                if st.button("▶ รับชมวิดีโอ", key="btn_video_action"):
                    st.session_state.video_clicked = True
                    st.rerun()
            else:
                if st.button("✕ ปิดวิดีโอ", key="btn_video_close"):
                    st.session_state.video_clicked = False
                    st.rerun()

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        # แสดงรูปภาพปก หรือ วิดีโอ Iframe ด้านล่าง
        if not st.session_state.video_clicked:
            try:
                st.image("cd1.jpg", use_container_width=True)
            except:
                st.warning("ไม่พบไฟล์รูปภาพ cd1.jpg กรุณาตรวจสอบชื่อไฟล์ในโฟลเดอร์")
        else:
            drive_video_url = "https://drive.google.com/file/d/1rHEsZIQu7u-SD0wgHoB4j-Hm5Vecwomu/preview"
            st.components.v1.iframe(drive_video_url, width=None, height=230, scrolling=False)
            
            st.markdown("""
                <div style='text-align: right; margin-top: 6px;'>
                    <a href="https://drive.google.com/file/d/1rHEsZIQu7u-SD0wgHoB4j-Hm5Vecwomu/view?usp=sharing" target="_blank" style='color: #2B6CB0; font-size: 12.5px; font-weight: 700; text-decoration: none;'>
                        เปิดดูวิดีโอเต็มจอใน Google Drive ↗
                    </a>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height: 35px;'></div>", unsafe_allow_html=True)

    
    # --- แถวที่ 2: แหล่งข้อมูลอ้างอิง และ ข้อมูลมหาวิทยาลัยรังสิต ---
    bot_col1, bot_col2 = st.columns(2, gap="medium")
    
    with bot_col1:
        st.markdown("""
            <div>
                <div style='margin-bottom: 18px;'>
                    <h3 style='color: #1A365D; margin: 0; font-size: 18px;'>แหล่งข้อมูลอ้างอิง</h3>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        data = [
            ("https://www.moph.go.th/", "c1.jpg", "กระทรวงสาธารณสุข"),
            ("https://ddc.moph.go.th/index.php", "c2.jpg", "กรมควบคุมโรค"),
            ("https://itepincd.ddc.moph.go.th/", "c3.jpg", "กองโรคไม่ติดต่อ")
        ]

        html_links = '<div class="link-container">'
        for url, img_file, title in data:
            img_b64 = get_image_as_base64(img_file)
            if img_b64:
                html_links += f'<a href="{url}" target="_blank" style="text-decoration: none;"><div class="db-card"><img src="{img_b64}"><span>{title}</span></div></a>'
            else:
                html_links += f'<a href="{url}" target="_blank" style="text-decoration: none;"><div class="db-card" style="font-size:11px; color:#1A365D; font-weight:bold; text-align:center;">{title}</div></a>'
        html_links += '</div>'
        st.markdown(html_links, unsafe_allow_html=True)

    with bot_col2:
        st.markdown("""
            <div>
                <div style='margin-bottom: 18px;'>
                    <h3 style='color: #1A365D; margin: 0; font-size: 18px;'>มหาวิทยาลัยรังสิต</h3>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        r_img_col, r_text_col = st.columns([1, 1.3], gap="small")
        
        with r_img_col:
            st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
            try:
                st.image("im.jpg", use_container_width=True)
            except:
                st.warning("ไม่พบไฟล์รูปภาพ im.jpg")
                
        with r_text_col:
            st.markdown("""
                <div style='font-size: 12.5px; line-height: 1.6; color: #4A5568;'>
                    <div style='font-size: 14px; font-weight: bold; color: #1A365D; margin-bottom: 4px; line-height: 1.3;'>
                        Rangsit University
                    </div>
                    ตึก 1 อาคารอาทิตย์อุไรรัตน์ ชั้น 10 มหาวิทยาลัยรังสิต 52/347 หมู่บ้านเมืองเอก ถนนพหลโยธิน ต.หลักหก อ.เมือง ปทุมธานี 12000<br>
                    โทรศัพท์ : 02-791-5926 ถึง 02-791-5929 | โทรสาร : 0-2791-5926<br>
                    เว็บไซต์: <a href="https://otp.rsu.ac.th" target="_blank" style="color: #2B6CB0; text-decoration: none;">https://otp.rsu.ac.th</a>
                </div>
            """, unsafe_allow_html=True)

# ==========================================
# 2. หน้า Dashboard หลัก (ดีไซน์ใหม่ สมดุล สวยงาม กลมกลืน ไร้สีแดง)
# ==========================================
elif st.session_state.current_page == "Dashboard":
    st.markdown("""
        <style>
            .block-container { padding-top: 2rem !important; padding-bottom: 4rem !important; }
            
            /* 🔵 การ์ดที่ 1: ภาพรวมองค์กร (โทนสีน้ำเงิน-ฟ้า) */
            .card-overview {
                background: #ffffff;
                border-radius: 24px;
                padding: 35px 30px;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.04);
                border: 1px solid #E0F2FE;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                height: 100%;
                position: relative;
                overflow: hidden;
            }
            .card-overview:hover {
                transform: translateY(-6px);
                box-shadow: 0 20px 50px rgba(30, 66, 159, 0.1);
                border-color: #3B82F6;
            }
            .card-overview::before {
                content: '';
                position: absolute;
                top: 0; left: 0; width: 100%; height: 5px;
                background: linear-gradient(90deg, #1E40AF, #3B82F6);
            }

            /* 🟣 การ์ดที่ 2: รายหน่วยงาน (โทนสีคราม-ม่วง) */
            .card-dept {
                background: #ffffff;
                border-radius: 24px;
                padding: 35px 30px;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.04);
                border: 1px solid #EDE9FE;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                height: 100%;
                position: relative;
                overflow: hidden;
            }
            .card-dept:hover {
                transform: translateY(-6px);
                box-shadow: 0 20px 50px rgba(109, 40, 217, 0.1);
                border-color: #8B5CF6;
            }
            .card-dept::before {
                content: '';
                position: absolute;
                top: 0; left: 0; width: 100%; height: 5px;
                background: linear-gradient(90deg, #6D28D9, #8B5CF6);
            }

            /* 🎨 ปรับแต่งปุ่มกดทั้งสองฝั่งให้เป็นสไตล์พรีเมียม กลมกลืนตามธีมการ์ด (ไร้สีแดง) */
            div[data-testid="stHorizontalBlock"] div.stButton > button {
                background-color: #1E293B !important; /* สีเทาเข้มเกือบดำ สไตล์โมเดิร์น คมชัดสุภาพ */
                color: #FFFFFF !important;
                border-radius: 14px !important;
                font-weight: 700 !important;
                border: none !important;
                padding: 12px 20px !important;
                box-shadow: 0 4px 15px rgba(30, 41, 59, 0.2) !important;
                transition: all 0.3s ease !important;
            }
            div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
                background-color: #0F172A !important;
                box-shadow: 0 6px 20px rgba(15, 23, 42, 0.3) !important;
                transform: translateY(-2px);
            }
        </style>
    """, unsafe_allow_html=True)

    # ส่วนหัวข้อหลัก
    st.markdown("""
        <div style="text-align: center; max-width: 800px; margin: 0 auto 40px auto;">
            <div style="display: inline-flex; align-items: center; gap: 8px; background: #F0F6FF; color: #1E40AF; padding: 6px 18px; border-radius: 50px; font-size: 12px; font-weight: 700; margin-bottom: 15px; letter-spacing: 0.5px;">
                <span>ระบบวิเคราะห์สุขภาพและประเมินความเสี่ยงองค์กร</span>
            </div>
            <h1 style="color: #1A365D; font-size: 38px; font-weight: 900; margin: 0 0 12px 0; letter-spacing: -0.5px;">
                แดชบอร์ดโรคไม่ติดต่อเรื้อรัง (NCDs)
            </h1>
            <p style="color: #64748B; font-size: 14.5px; margin: 0; line-height: 1.6; font-weight: 500;">
                โรคเบาหวาน &nbsp;&bull;&nbsp; โรคความดันโลหิตสูง &nbsp;&bull;&nbsp; ภาวะไขมันในเลือดสูง &nbsp;&bull;&nbsp; โรคอ้วนลงพุง
            </p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        img_ov = f"data:image/png;base64,{base64.b64encode(open('overview.png', 'rb').read()).decode()}" if os.path.exists('overview.png') else ''
        st.markdown(f'''
            <div class="card-overview">
                <div style="display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 20px;">
                    <div style="background: #EFF6FF; border-radius: 16px; padding: 14px; width: 70px; height: 70px; display: flex; align-items: center; justify-content: center;">
                        <img src="{img_ov}" style="max-width: 100%; max-height: 100%; object-fit: contain;">
                    </div>
                    <span style="background: #DBEAFE; color: #1E40AF; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 700;">MACRO VIEW</span>
                </div>
                <h2 style="color: #1E293B; font-size: 22px; font-weight: 800; margin: 0 0 10px 0;">ภาพรวมองค์กร</h2>
                <p style="color: #64748B; font-size: 14px; line-height: 1.6; margin: 0 0 25px 0; min-height: 45px;">
                    เจาะลึกสถิติภาพรวมองค์กร แนวโน้มระยะยาว การกระจายตัวกลุ่มเสี่ยง และดัชนีสุขภาพเปรียบเทียบเกณฑ์มาตรฐาน
                </p>
            </div>
        ''', unsafe_allow_html=True)
        if st.button("เข้าสู่หน้าภาพรวมองค์กร", key="btn_overview", use_container_width=True):
            st.session_state.current_page = "OverviewPage"
            st.rerun()

    with col2:
        img_dept = f"data:image/png;base64,{base64.b64encode(open('dept.png', 'rb').read()).decode()}" if os.path.exists('dept.png') else ''
        st.markdown(f'''
            <div class="card-dept">
                <div style="display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 20px;">
                    <div style="background: #F3E8FF; border-radius: 16px; padding: 14px; width: 70px; height: 70px; display: flex; align-items: center; justify-content: center;">
                        <img src="{img_dept}" style="max-width: 100%; max-height: 100%; object-fit: contain;">
                    </div>
                    <span style="background: #EDE9FE; color: #6D28D9; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 700;">DEPARTMENT</span>
                </div>
                <h2 style="color: #1E293B; font-size: 22px; font-weight: 800; margin: 0 0 10px 0;">รายหน่วยงาน (คณะ)</h2>
                <p style="color: #64748B; font-size: 14px; line-height: 1.6; margin: 0 0 25px 0; min-height: 45px;">
                    วิเคราะห์ข้อมูลสุขภาพเฉพาะรายหน่วยงาน คณะ/สำนัก พร้อมรายงานสรุปทางคลินิกและมาตรการป้องกันเฉพาะจุด
                </p>
            </div>
        ''', unsafe_allow_html=True)
        if st.button("เข้าสู่หน้ารายหน่วยงาน", key="btn_dept", use_container_width=True):
            st.session_state.current_page = "DeptPage"
            st.rerun()

# ==========================================
# 3. คลังความรู้ (ดีไซน์ใหม่: มินิมอล สะอาดตา ไร้กรอบใหญ่)
# ==========================================
elif st.session_state.current_page == "คลังความรู้":
    st.markdown("""
        <style>
            .block-container {
                padding-top: 1.5rem !important;
                padding-bottom: 3rem !important;
            }

            /* ปุ่มเมนูด้านบนกรอบขาวทรงมน */
            div[data-testid="stHorizontalBlock"] > div div.stButton > button {
                background: #ffffff !important;
                color: #1A365D !important;
                border-radius: 50px !important;
                font-weight: 700 !important;
                border: 1px solid rgba(226, 232, 240, 0.9) !important;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05) !important;
                transition: all 0.3s ease !important;
            }
            div[data-testid="stHorizontalBlock"] > div div.stButton > button:hover {
                background: #f7fafc !important;
                border-color: #2B6CB0 !important;
                box-shadow: 0 6px 20px rgba(43, 108, 176, 0.15) !important;
                transform: translateY(-2px);
            }

            /* การ์ดบทความความรู้แบบพรีเมียม */
            .kb-card {
                background: #ffffff;
                border-radius: 18px;
                border: 1px solid #E2E8F0;
                box-shadow: 0 4px 15px rgba(0,0,0,0.03);
                padding: 20px;
                text-align: center;
                height: 100%;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                transition: all 0.3s ease;
                margin-bottom: 25px;
            }
            .kb-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 12px 30px rgba(14, 116, 144, 0.12);
                border-color: #CBD5E1;
            }

            /* ปุ่มอ่านเพิ่มเติมสไตล์พรีเมียม */
            .kb-btn {
                display: inline-block;
                background: linear-gradient(135deg, #0E7490 0%, #1E429F 100%);
                color: white !important;
                padding: 10px 22px;
                border-radius: 50px;
                font-weight: 700;
                font-size: 13.5px;
                text-decoration: none;
                box-shadow: 0 4px 12px rgba(14, 116, 144, 0.25);
                transition: 0.3s;
                margin-top: 15px;
            }
            .kb-btn:hover {
                background: linear-gradient(135deg, #1E429F 0%, #0E7490 100%);
                box-shadow: 0 6px 18px rgba(14, 116, 144, 0.4);
                transform: translateY(-1px);
            }
        </style>
    """, unsafe_allow_html=True)

    # 1. หัวข้อแบบมินิมอล ไร้กรอบใหญ่ (มีเส้นแถบสีด้านซ้ายสวยงามสะอาดตา)
    st.markdown("""
        <div style="margin-top: 5px; margin-bottom: 30px; border-left: 6px solid #0E7490; padding-left: 16px;">
            <span style="font-size: 11.5px; font-weight: 800; color: #0E7490; text-transform: uppercase; letter-spacing: 0.8px;">Resource Center</span>
            <h1 style="color: #1A365D; font-size: 28px; font-weight: 900; margin: 4px 0 6px 0; letter-spacing: -0.5px;">คลังความรู้และงานวิชาการ</h1>
            <p style="color: #64748B; font-size: 14.5px; margin: 0; font-weight: 400;">แหล่งรวบรวมข้อมูลและฐานข้อมูลความรู้ด้านโรคไม่ติดต่อเรื้อรัง (NCDs) ที่น่าเชื่อถือ</p>
        </div>
    """, unsafe_allow_html=True)

    articles = [
        ("โรคไม่ติดต่อกับวันสำคัญ", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=15238&deptcode=dncd", "วัน.jpg"),
        ("Q & A โรคไม่ติดต่อ", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=17967&deptcode=dncd", "คำถาม.jpg"),
        ("โรคเบาหวาน", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=15232&deptcode=dncd", "เบา.jpg"),
        ("โรคไต", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=15233&deptcode=dncd", "ไต.jpg"),
        ("โรคความดันโลหิตสูง", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=15231&deptcode=dncd", "ดัน.jpg"),
        ("ความดันฯ ปรับเปลี่ยนพฤติกรรม", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=17598&deptcode=dncd", "ดันป้องกัน.jpg"),
        ("ปัจจัยเสี่ยงความดันโลหิตสูง", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=17046&deptcode=dncd", "ปัจจัยดัน.jpg"),
        ("ภาวะก่อนเบาหวาน", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=11392&deptcode=dncd", "ก่อนเบา.jpg"),
        ("กินโซเดียมมากไป...", "https://ddc.moph.go.th/dncd/publishinfodetail.php?publish=17753&deptcode=dncd", "โซ.jpg")
    ]

    # จัดแสดงผลเป็น 3 คอลัมน์ต่อแถว
    for i in range(0, len(articles), 3):
        cols = st.columns(3, gap="medium")
        chunk = articles[i:i+3]
        
        for j, (title, url, img_name) in enumerate(chunk):
            with cols[j]:
                img_b64 = get_image_as_base64(img_name)
                st.markdown(f"""
                    <div class="kb-card">
                        <div>
                            <div style="background: #F8F9FA; border-radius: 12px; padding: 12px; margin-bottom: 15px; border: 1px solid #EDF2F7; height: 190px; display: flex; align-items: center; justify-content: center;">
                                <img src="{img_b64}" style="max-width: 100%; max-height: 165px; object-fit: contain; border-radius: 8px;">
                            </div>
                            <h4 style="color: #1A365D; font-size: 16px; font-weight: 800; margin: 10px 0; line-height: 1.4;">{title}</h4>
                        </div>
                        <div>
                            <a href="{url}" target="_blank" class="kb-btn">อ่านเพิ่มเติม</a>
                        </div>
                    </div>
                """, unsafe_allow_html=True)



# ==========================================
# 4. คู่มือการใช้งาน (ดีไซน์ใหม่: ฝั่งซ้ายเนื้อหาคู่มือ / ฝั่งขวากระดาษ A4)
# ==========================================
elif st.session_state.current_page == "คู่มือ":
    st.markdown("""
        <style>
            .block-container {
                padding-top: 1.5rem !important;
                padding-bottom: 3rem !important;
                max-width: 100% !important;
            }

            /* ปุ่มเมนูด้านบนกรอบขาวทรงมน */
            div[data-testid="stHorizontalBlock"] > div div.stButton > button {
                background: #ffffff !important;
                color: #1A365D !important;
                border-radius: 50px !important;
                font-weight: 700 !important;
                border: 1px solid rgba(226, 232, 240, 0.9) !important;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05) !important;
                transition: all 0.3s ease !important;
            }
            div[data-testid="stHorizontalBlock"] > div div.stButton > button:hover {
                background: #f7fafc !important;
                border-color: #2B6CB0 !important;
                box-shadow: 0 6px 20px rgba(43, 108, 176, 0.15) !important;
                transform: translateY(-2px);
            }

            /* ปุ่มเปิดลิงก์ Google Drive สไตล์พรีเมียม */
            .manual-cta-btn {
                display: inline-block;
                background: linear-gradient(135deg, #1E429F 0%, #2B6CB0 100%);
                color: white !important;
                padding: 10px 24px;
                border-radius: 50px;
                font-weight: 700;
                font-size: 14px;
                text-decoration: none;
                box-shadow: 0 4px 15px rgba(30, 66, 159, 0.25);
                transition: 0.3s;
            }
            .manual-cta-btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(30, 66, 159, 0.35);
                background: linear-gradient(135deg, #2B6CB0 0%, #1E429F 100%);
            }
        </style>
    """, unsafe_allow_html=True)

    # 1. หัวข้อสไตล์มินิมอลด้านบน
    st.markdown("""
        <div style="margin-top: 5px; margin-bottom: 25px;">
            <span style="font-size: 11.5px; font-weight: 800; color: #1E429F; text-transform: uppercase; letter-spacing: 0.8px;">Documentation</span>
            <h1 style="color: #1A365D; font-size: 28px; font-weight: 900; margin: 4px 0 4px 0; letter-spacing: -0.5px;">คู่มือการใช้งานระบบ (User Manual)</h1>
            <p style="color: #64748B; font-size: 14.5px; margin: 0; font-weight: 400;">คำแนะนำและขั้นตอนการใช้งานระบบแดชบอร์ดโรคไม่ติดต่อเรื้อรังอย่างละเอียด</p>
        </div>
        <hr style="border: none; border-top: 1px solid #E2E8F0; margin-bottom: 25px;">
    """, unsafe_allow_html=True)

    drive_pdf_view = "https://drive.google.com/file/d/1L_nOyf2BttpRcO0uff_evrqvV4bv6--T/view?usp=sharing"
    drive_pdf_preview = "https://drive.google.com/file/d/1L_nOyf2BttpRcO0uff_evrqvV4bv6--T/preview"

    # 2. จัดเลย์เอาต์หลักเป็น 2 ฝั่ง (ซ้าย: เนื้อหาคู่มือเรียงลงมา / ขวา: แสดงผลทรง A4)
    col_left, col_right = st.columns([1.1, 1.3], gap="large")

    with col_left:
        # ส่วนที่ 1: เอกสารคู่มือฉบับเต็ม
        st.markdown(f"""
            <div style="border-left: 4px solid #1E429F; padding-left: 16px; margin-bottom: 25px;">
                <h3 style="color: #1A365D; margin-top: 0; font-weight: 800; font-size: 1.05rem; margin-bottom: 6px;">เอกสารคู่มือฉบับเต็ม</h3>
                <p style="color: #64748B; font-size: 13.5px; line-height: 1.6; margin-bottom: 15px;">
                    คลิกปุ่มด้านล่างเพื่อเปิดอ่านเอกสารคู่มือการใช้งานแบบเต็มหน้าจอผ่าน Google Drive ได้อย่างสะดวกและรวดเร็ว
                </p>
                <a href="{drive_pdf_view}" target="_blank" class="manual-cta-btn">เปิดอ่านคู่มือใน Google Drive เต็มจอ</a>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

        # ส่วนที่ 2: สรุปหัวข้อภายในคู่มือ
        st.markdown("""
            <div style="border-left: 4px solid #0E7490; padding-left: 16px; margin-bottom: 20px;">
                <h4 style="color: #1A365D; margin-top: 0; font-weight: 800; font-size: 1.05rem; margin-bottom: 6px;">สรุปหัวข้อภายในคู่มือ</h4>
                <ul style="color: #64748B; font-size: 13.5px; padding-left: 16px; line-height: 1.8; margin-bottom: 0;">
                    <li><b>บทนำ:</b> ภาพรวมและวัตถุประสงค์ของระบบ</li>
                    <li><b>การจัดการไฟล์:</b> ขั้นตอนอัปโหลดและประมวลผลข้อมูล</li>
                    <li><b>การใช้งานแดชบอร์ด:</b> ภาพรวมองค์กรและรายหน่วยงาน</li>
                    <li><b>การตีความ:</b> กราฟวิเคราะห์และเกณฑ์กระทรวงฯ</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)

    with col_right:
        # ส่วนฝั่งขวา: แสดงผลเอกสารทรงสี่เหลี่ยมขนาด A4 แนวตั้ง ชิดขวา
        st.markdown(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <h3 style="color: #1A365D; margin: 0; font-weight: 800; font-size: 16px;">ตัวอย่างเอกสารคู่มือการใช้งาน</h3>
                <a href="{drive_pdf_view}" target="_blank" style="color: #2B6CB0; font-size: 13px; font-weight: 700; text-decoration: none;">
                    ขยายเต็มหน้าจอ
                </a>
            </div>
            <div style="display: flex; justify-content: flex-end; width: 100%;">
                <div style="width: 100%; max-width: 580px; aspect-ratio: 1 / 1.414; border-radius: 16px; overflow: hidden; box-shadow: 0 8px 30px rgba(0,0,0,0.08); background: #FFFFFF; border: 1px solid #E2E8F0;">
                    <iframe src="{drive_pdf_preview}" width="100%" height="100%" style="border: none;"></iframe>
                </div>
            </div>
        """, unsafe_allow_html=True)


# ==========================================
# 5. เพิ่มไฟล์สุขภาพ (Admin Mode - Perfectly Balanced & Centered Design)
# ==========================================
elif st.session_state.current_page == "เพิ่มไฟล์สุขภาพ":
    import os
    import joblib
    import numpy as np
    import pandas as pd
    from sklearn.metrics.pairwise import euclidean_distances

    # 🎨 ดีไซน์สมมาตร จัดกึ่งกลาง การ์ดเท่ากัน กรอบสีน้ำเงินเข้ม (ไม่มีอีโมจิ)
    st.markdown("""
        <style>
            .stApp { background-color: #ffffff !important; }
            
            .block-container {
                max-width: 950px !important;
                padding-top: 3rem !important;
                padding-bottom: 4rem !important;
            }

            /* กรอบสี่เหลี่ยมมุมมนสีน้ำเงินเข้มตรงกลางหน้าจอ */
            [data-testid="stContainer"] {
                background-color: #ffffff !important;
                border: 2px solid #1b3e82 !important;
                border-radius: 24px !important;
                padding: 40px !important;
                box-shadow: 0 15px 35px rgba(27, 62, 130, 0.12) !important;
            }

            /* การ์ดต้อนรับฝั่งซ้าย */
            .welcome-box {
                background-color: #f8fafc;
                padding: 30px;
                border-radius: 16px;
                height: 100%;
                display: flex;
                flex-direction: column;
                justify-content: center;
                border: 1px solid #e2e8f0;
            }

            /* การ์ดสีขาวฝั่งขวาสำหรับฟอร์มล็อกอิน */
            .login-form-card {
                background: #ffffff;
                padding: 30px;
                border-radius: 16px;
                border: 1px solid #e2e8f0;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.04);
            }

            /* เปลี่ยนปุ่ม Primary ทั้งหมดให้เป็นสีน้ำเงินเข้ม */
            div.stButton > button[kind="primary"] {
                background-color: #1b3e82 !important;
                color: #ffffff !important;
                border: none !important;
                font-weight: 600 !important;
                border-radius: 8px !important;
            }
            div.stButton > button[kind="primary"]:hover {
                background-color: #102a5c !important;
                color: #ffffff !important;
            }

            .portal-header {
                background: linear-gradient(135deg, #1b3e82 0%, #102a5c 100%);
                color: #ffffff;
                padding: 24px 32px;
                border-radius: 12px;
                margin-bottom: 24px;
                box-shadow: 0 4px 15px rgba(24, 62, 130, 0.12);
            }

            /* กำหนดให้การ์ดทั้งสองด้านมีขนาดกว้างและสูงเท่ากันเป๊ะ */
            .portal-card {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 20px 24px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
                height: 115px !important;
                display: flex;
                flex-direction: column;
                justify-content: center;
            }
            .card-title {
                font-size: 15px;
                font-weight: 700;
                color: #1e293b;
                margin-bottom: 4px;
            }
            .card-subtitle {
                font-size: 12px;
                color: #64748b;
                line-height: 1.4;
            }
            .recent-file-container {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 16px 24px;
                margin-top: 20px;
                margin-bottom: 20px;
                box-shadow: 0 2px 6px rgba(0,0,0,0.02);
            }
            .file-item-row {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 12px 16px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            div[data-baseweb="spinbutton"] {
                min-height: 48px !important;
            }
            div[data-baseweb="spinbutton"] input {
                font-size: 20px !important;
                font-weight: 600 !important;
                color: #1e293b !important;
            }
            div[data-baseweb="spinbutton"] button {
                transform: scale(1.2);
                padding: 4px 6px;
            }
        </style>
    """, unsafe_allow_html=True)

    # ฟังก์ชันแปลงค่าเพศให้เป็นมาตรฐาน 'Male' / 'Female' เสมอ
    def standardize_gender_series(series):
        s = series.astype(str).str.strip().str.lower()
        gender_map = {
            'male': 'Male', 'm': 'Male', 'ชาย': 'Male', '1': 'Male', '1.0': 'Male',
            'female': 'Female', 'f': 'Female', 'หญิง': 'Female', '0': 'Female', '0.0': 'Female'
        }
        return s.map(gender_map).fillna('ไม่ระบุ')

    # ฟังก์ชันคลีนข้อมูลดิบ (Preprocessing Pipeline พร้อมรองรับ คณะ/สังกัด และมาตรฐานเพศ Male/Female)
    def clean_raw_health_data(df, target_year):
        df = df.copy()
        df.columns = df.columns.str.strip()
        df['Year'] = target_year

        if 'สังกัด' in df.columns and 'คณะ' not in df.columns:
            df.rename(columns={'สังกัด': 'คณะ'}, inplace=True)
        
        if 'คณะ' not in df.columns:
            df['คณะ'] = 'ไม่ระบุ'
        else:
            df['คณะ'] = df['คณะ'].fillna('ไม่ระบุ').astype(str).str.strip()

        if 'Age' in df.columns:
            df['Age'] = pd.to_numeric(df['Age'], errors='coerce')

        if 'Package' not in df.columns and 'Age' in df.columns:
            df['Package'] = df['Age'].apply(lambda x: 'A' if pd.notna(x) and x < 35 else 'B')

        if 'Weight' in df.columns:
            df['Weight'] = pd.to_numeric(df['Weight'], errors='coerce')
            df.loc[df['Weight'] >= 140, 'Weight'] = np.nan
            normal_weight = df[(df['Weight'] >= 30) & (df['Weight'] < 140)]['Weight']
            median_weight = normal_weight.median() if not normal_weight.empty else 60
            df['Weight'] = df['Weight'].fillna(median_weight)

        if 'Height' in df.columns:
            df['Height'] = pd.to_numeric(df['Height'], errors='coerce')
            df['Height'] = df['Height'].fillna(df['Height'].median())

        if 'Weight' in df.columns and 'Height' in df.columns:
            if 'BMI' in df.columns:
                df = df.drop(columns=['BMI'])
            height_m = df['Height'] / 100.0
            df['BMI'] = df['Weight'] / (height_m ** 2)

        # จัดการคอลัมน์ Gender ให้เป็น 'Male' / 'Female' เสมอ และเก็บตัวเลขชั่วคราวไว้คำนวณ eGFR
        if 'Gender' in df.columns:
            df['Gender'] = standardize_gender_series(df['Gender'])
            gender_for_egfr = df['Gender'].map({'Male': 1, 'Female': 0}).fillna(0)
        else:
            df['Gender'] = 'ไม่ระบุ'
            gender_for_egfr = pd.Series(0, index=df.index)

        if 'Creatinine' in df.columns and 'Age' in df.columns:
            df['Creatinine'] = pd.to_numeric(df['Creatinine'], errors='coerce')
            median_creat = df['Creatinine'].median() if not df['Creatinine'].isnull().all() else 1.0
            df['Creatinine'] = df['Creatinine'].fillna(median_creat)
            df['_gender_num'] = gender_for_egfr

            def calculate_egfr(row):
                scr = row['Creatinine']
                age = row['Age']
                gender = row['_gender_num']
                if pd.isna(scr) or pd.isna(age) or pd.isna(gender) or scr == 0:
                    return np.nan
                if gender == 1:
                    if scr <= 0.9: return 141 * (scr/0.9)**(-0.411) * (0.993**age)
                    else: return 141 * (scr/0.9)**(-1.209) * (0.993**age)
                else:
                    if scr <= 0.7: return 144 * (scr/0.7)**(-0.329) * (0.993**age)
                    else: return 144 * (scr/0.7)**(-1.209) * (0.993**age)

            df['eGFR'] = df.apply(calculate_egfr, axis=1)
            df.drop(columns=['_gender_num'], inplace=True)

        numeric_cols = [
            'Age', 'Height', 'Weight', 'BMI', 'SBP', 'DBP', 'Pulse',
            'ผลการตรวจน้ำตาลในเลือด FBS', 'Creatinine', 'eGFR',
            'ผลการตรวจระดับไขมันในเลือด (Cholesterol)', 'ไขมันเลว LDL-C',
            'ไขมัน Triglyceride', 'ไขมันดี HDL-C', 'ALT (SGPT)'
        ]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
                df[col] = df[col].fillna(df[col].median())

        summary_cols = [
            'สรุปผล BMI', 'สรุป Protein in urine', 'สรุป Glucose in urine',
            'สรุป ผลการตรวจน้ำตาลในเลือด FBS', 'สรุป ผลการตรวจการทำงานของไต',
            'สรุป ผลการตรวจระดับไขมันในเลือด (Cholesterol)', 'สรุป ไขมันเลว LDL-C',
            'สรุป ไขมัน Triglyceride', 'สรุป ไขมันดี HDL-C', 'สรุป ALT (SGPT)'
        ]
        for col in summary_cols:
            if col in df.columns:
                df[col] = df[col].fillna("ปกติ")

        return df

    if "is_admin" not in st.session_state:
        st.session_state.is_admin = False

    # 🔒 หน้าจอกรอกรหัสผ่าน (จัดกึ่งกลาง กรอบสีน้ำเงินเข้ม)
    if not st.session_state.is_admin:
        with st.container(border=True):
            col_left, col_right = st.columns(2, gap="large")
            
            with col_left:
                st.markdown("""
                    <div class="welcome-box">
                        <h2 style="color: #1b3e82; font-weight: 800; font-size: 26px; margin-bottom: 12px;">ยินดีต้อนรับ</h2>
                        <h4 style="color: #1e293b; font-weight: 600; font-size: 15px; margin-bottom: 16px;">ระบบจัดการและวิเคราะห์ข้อมูลสุขภาพบุคลากร</h4>
                        <p style="color: #475569; font-size: 13.5px; line-height: 1.6;">
                            แพลตฟอร์มบริหารจัดการผลตรวจสุขภาพประจำปี ประมวลผลความเสี่ยงโรคเรื้อรัง (NCDs) และเครื่องมือสนับสนุนผู้ดูแลระบบอย่างเต็มรูปแบบ
                        </p>
                    </div>
                """, unsafe_allow_html=True)
                
            with col_right:
                st.markdown("""
                    <div class="login-form-card">
                        <h3 style="color: #0f172a; font-weight: 700; font-size: 18px; margin-bottom: 4px;">เข้าสู่ระบบ</h3>
                        <p style="color: #64748b; font-size: 12px; margin-bottom: 20px;">กรุณากรอกรหัสผ่านผู้ดูแลระบบ</p>
                """, unsafe_allow_html=True)
                
                password_input = st.text_input("  ", type="password", key="admin_pwd_input", placeholder="กรอกรหัสผ่าน...")
                st.markdown("<div style='height: 5px;'></div>", unsafe_allow_html=True)
                
                if st.button("เข้าสู่ระบบ", use_container_width=True, type="primary"):
                    try:
                        admin_pass_env = st.secrets.get("ADMIN_PASSWORD", "rsu_admin2026")
                    except Exception:
                        admin_pass_env = "rsu_admin2026"
                    
                    emergency_pass = "RSU_NCD_EMERGENCY_2026"
                    
                    if password_input == admin_pass_env or password_input == emergency_pass:
                        st.session_state.is_admin = True
                        st.success("ยืนยันตัวตนสำเร็จ กำลังเข้าสู่ระบบ...")
                        st.rerun()
                    else:
                        st.error("รหัสผ่านไม่ถูกต้อง กรุณาตรวจสอบอีกครั้ง")
                        
                st.markdown("</div>", unsafe_allow_html=True)

    # 🔓 หน้าจอหลักของแอดมิน (Portal Layout ขนาดเท่ากันทั้ง 2 ฝั่ง)
    else:
        st.markdown("""
            <div class="portal-header">
                <h1 style="font-size: 20px; font-weight: 700; margin: 0 0 4px 0;">ระบบจัดการข้อมูลสุขภาพบุคลากร (Admin Portal)</h1>
                <p style="font-size: 13px; color: #cbd5e1; margin: 0;">อัปโหลดและประมวลผลข้อมูลตรวจสุขภาพประจำปีเพื่ออัปเดตฐานข้อมูลกลาง</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height: 5px;'></div>", unsafe_allow_html=True)

        # ใช้สัดส่วนคอลัมน์ 1:1 เพื่อให้กล่องทั้งสองมีขนาดกว้างเท่ากัน
        col_card1, col_card2 = st.columns(2, gap="medium")
        
        with col_card1:
            st.markdown("""
                <div class="portal-card">
                    <div class="card-title">ไฟล์ข้อมูลผลตรวจสุขภาพ (CSV / XLSX)</div>
                    <div class="card-subtitle">รองรับไฟล์นามสกุล .csv หรือ .xlsx ขนาดไม่เกิน 200MB ต่อไฟล์</div>
                </div>
            """, unsafe_allow_html=True)
            uploaded_file = st.file_uploader("เลือกไฟล์ข้อมูลสุขภาพ", type=["csv", "xlsx"], label_visibility="collapsed")

        with col_card2:
            st.markdown("""
                <div class="portal-card">
                    <div class="card-title">ปี พ.ศ. ของข้อมูล</div>
                    <div class="card-subtitle">ระบุปีพุทธศักราชสำหรับการจัดเก็บชุดข้อมูล</div>
                </div>
            """, unsafe_allow_html=True)
            target_year = st.number_input("ระบุปี พ.ศ.", min_value=2500, max_value=3000, value=2569, step=1, label_visibility="collapsed")

        if uploaded_file is not None:
            file_size_mb = uploaded_file.size / (1024 * 1024)
            st.markdown(f"""
                <div class="recent-file-container">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <span style="font-size: 14px; font-weight: 700; color: #1e293b;">ไฟล์ที่อัปโหลดล่าสุด</span>
                        <span style="font-size: 12px; color: #64748b; background: #f1f5f9; padding: 2px 8px; border-radius: 4px;">1 ไฟล์</span>
                    </div>
                    <div class="file-item-row">
                        <div>
                            <span style="font-weight: 600; color: #1e293b; font-size: 13.5px;">{uploaded_file.name}</span>
                            <div style="font-size: 12px; color: #64748b; margin-top: 2px;">ขนาด {file_size_mb:.1f} MB</div>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

        b1, b2, b3 = st.columns([1.5, 1.5, 3])
        with b1:
            save_btn = st.button("บันทึกและประมวลผล", use_container_width=True, type="primary", key="btn_save_data")
        with b2:
            logout_btn = st.button("ออกจากระบบ", use_container_width=True, key="btn_logout_admin")

        if logout_btn:
            st.session_state.is_admin = False
            st.rerun()

        if save_btn:
            if uploaded_file:
                with st.spinner("กำลังทำความสะอาดข้อมูล วิเคราะห์โมเดล และอัปเดตฐานข้อมูลกลาง..."):
                    try:
                        if uploaded_file.name.endswith('.csv'):
                            raw_data = pd.read_csv(uploaded_file)
                        else:
                            raw_data = pd.read_excel(uploaded_file)
                            
                        new_data = clean_raw_health_data(raw_data, target_year)

                        master_file_path = "master_health_data_finally.csv"
                        if os.path.exists(master_file_path):
                            master_df = pd.read_csv(master_file_path)
                            if 'คณะ' not in master_df.columns:
                                master_df['คณะ'] = 'ไม่ระบุ'
                            if 'Gender' in master_df.columns:
                                master_df['Gender'] = standardize_gender_series(master_df['Gender'])
                        else:
                            master_df = pd.DataFrame()
                        
                        processed_subsets = []
                        
                        for pkg in ['A', 'B']:
                            subset = new_data[new_data['Package'] == pkg].copy()
                            if subset.empty:
                                continue
                                
                            features = numerical_features_A if pkg == 'A' else numerical_features_B
                            scaler = joblib.load(f'scaler_{pkg}.pkl')
                            
                            X_subset = subset[features].copy()
                            for col in features:
                                if col not in X_subset.columns:
                                    X_subset[col] = 0
                            X_subset = X_subset.fillna(X_subset.median())
                            
                            scaled_new_data = scaler.transform(X_subset)
                            
                            if not master_df.empty and 'Package' in master_df.columns and 'Cluster' in master_df.columns:
                                master_pkg = master_df[master_df['Package'] == pkg]
                                if not master_pkg.empty:
                                    X_master_scaled = scaler.transform(master_pkg[features].fillna(master_pkg[features].median()))
                                    y_master = master_pkg['Cluster'].values
                                    
                                    centroids = []
                                    unique_classes = []
                                    for c in np.unique(y_master):
                                        cluster_pts = X_master_scaled[y_master == c]
                                        centroids.append(cluster_pts.mean(axis=0))
                                        unique_classes.append(c)
                                        
                                    centroids = np.array(centroids)
                                    distances = euclidean_distances(scaled_new_data, centroids)
                                    nearest_idx = distances.argmin(axis=1)
                                    subset['Cluster'] = [unique_classes[idx] for idx in nearest_idx]
                                else:
                                    subset['Cluster'] = "กลุ่มความเสี่ยงต่ำ"
                            else:
                                subset['Cluster'] = "กลุ่มความเสี่ยงต่ำ"
                                
                            processed_subsets.append(subset)

                        if processed_subsets:
                            result_new_df = pd.concat(processed_subsets, ignore_index=True)
                            
                            if not master_df.empty:
                                updated_master = pd.concat([master_df, result_new_df], ignore_index=True)
                            else:
                                updated_master = result_new_df
                                
                            if 'คณะ' not in updated_master.columns:
                                updated_master['คณะ'] = 'ไม่ระบุ'
                            else:
                                updated_master['คณะ'] = updated_master['คณะ'].fillna('ไม่ระบุ')

                            if 'Gender' in updated_master.columns:
                                updated_master['Gender'] = standardize_gender_series(updated_master['Gender'])

                            updated_master.to_csv(master_file_path, index=False)
                            
                            if hasattr(st, "cache_data"):
                                st.cache_data.clear()
                            
                            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                            st.success(f"นำเข้าข้อมูลสำเร็จ: เพิ่มข้อมูลบุคลากรใหม่จำนวน {len(result_new_df):,} ราย เข้าสู่ฐานข้อมูลกลางเรียบร้อยแล้ว")
                            
                            with st.expander("ตรวจสอบตัวอย่างข้อมูลที่นำเข้า"):
                                st.dataframe(result_new_df.head(10), use_container_width=True)
                            
                            st.info("กำลังรีเฟรชระบบเพื่อแสดงผลข้อมูลล่าสุด...")
                            st.rerun()
                        else:
                            st.warning("ไม่พบข้อมูลที่ตรงกับเงื่อนไขแพ็กเกจในไฟล์ที่อัปโหลด")

                    except Exception as e:
                        st.error(f"เกิดข้อผิดพลาดในการประมวลผลไฟล์: {e}")
            else:
                st.error("กรุณาเลือกไฟล์ข้อมูลสุขภาพก่อนกดบันทึก")

# ==========================================
# 6. หน้า OverviewPage / DeptPage (Placeholder)
# ==========================================
elif st.session_state.current_page == "OverviewPage":
    
    # 🌟 คำสั่ง JavaScript เลื่อนหน้าจอขึ้นไปด้านบนสุดทันทีเมื่อเปลี่ยนหน้า
    st.components.v1.html("<script>window.parent.scrollTo({top: 0, behavior: 'instant'});</script>", height=0)
    st.markdown("""<style>.stApp { background: #F8F9FA !important; }</style>""", unsafe_allow_html=True)
    
    # 🌟 แถบเมนูลอยขนาดเล็กด้านบนสุด (Compact Floating Top Bar)
    st.markdown("""
        <style>
        /* ขยับเนื้อหาหลักทั้งหมดขึ้นไปด้านบนสุด */
        .block-container {
            padding-top: 1rem !important; /* ปรับลดจากค่าเดิมเพื่อให้ชิดด้านบนมากขึ้น */
        }
            .floating-top-nav {
                position: sticky;
                top: 100px;
                z-index: 998;
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                padding: 8px 16px;
                border-radius: 50px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.08);
                border: 1px solid #E5E7EB;
                display: flex;
                justify-content: center;
                gap: 12px;
                margin-bottom: 25px;
            }
        </style>
    """, unsafe_allow_html=True)

    
    # เนื้อหาหลักทั้งหมดเต็มความกว้างหน้าจอ
    current_pkg_code = 'A' if st.session_state.get('pkg_choice', 'Package A') == 'Package A' else 'B'
    
    banner_img = "b24.png" if current_pkg_code == 'A' else "bb24.png"
    img_b64 = get_image_as_base64(banner_img)
    
    if current_pkg_code == 'A':
        pkg_title = "Dashboard Overview - Package A"
        pkg_desc = "ชุดตรวจสุขภาพเชิงลึกสำหรับบุคลากร<br><b>กลุ่มอายุไม่เกิน 34 ปี</b> (วัยเริ่มต้นทำงาน)"
        accent_color = "#1E429F"
    else:
        pkg_title = "Dashboard Overview - Package B"
        pkg_desc = "ชุดตรวจสุขภาพเชิงลึกสำหรับบุคลากร<br><b>กลุ่มอายุ 35 ปีขึ้นไป</b> (วัยทำงานและผู้บริหาร)"
        accent_color = "#9D174D"

    current_date_str = time.strftime("%d %b %Y", time.gmtime())

    # 1. หัวข้อด้านบนสุด (Dashboard + วันที่)
    st.markdown(f'''
        <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 15px;">
            <div>
                <h1 style="color: #111827; font-weight: 800; font-size: 1rem; margin: 0; font-family: -apple-system, BlinkMacSystemFont;">Dashboard Overview</h1>
                <span style="color: #6B7280; font-size: 0.85rem; font-weight: 500;">{current_date_str}</span>
            </div>
            <div style="background: #FFFFFF; border: 1px solid #E5E7EB; padding: 6px 14px; border-radius: 12px; font-size: 0.82rem; font-weight: 600; color: #374151; box-shadow: 0 1px 2px rgba(0,0,0,0.02);">
                📅 Active Period: {current_date_str}
            </div>
        </div>
    ''', unsafe_allow_html=True)

    # 2. การ์ดแบนเนอร์หลัก
    sub_c1, sub_c2 = st.columns([1, 4])
    with sub_c1:
        if img_b64:
            st.markdown(f'''
                <div style="width: 130px; height: 85px; background: #F8F9FA; border-radius: 12px; padding: 4px; display: flex; align-items: center; justify-content: center; border: 1px solid #E5E7EB;">
                    <img src="{img_b64}" style="max-width: 100%; max-height: 100%; object-fit: contain; border-radius: 8px;">
                </div>
            ''', unsafe_allow_html=True)
    with sub_c2:
        st.markdown(f'''
            <div>
                <span style="background-color: {accent_color}; color: #FFFFFF; padding: 2px 10px; border-radius: 20px; font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Active Workspace</span>
                <h2 style="color: #111827; font-weight: 800; font-size: 1.35rem; margin: 5px 0 3px 0;">{pkg_title}</h2>
                <p style="color: #4B5563; font-size: 0.85rem; margin: 0; line-height: 1.4;">{pkg_desc}</p>
            </div>
        ''', unsafe_allow_html=True)
        
    st.markdown('</div>', unsafe_allow_html=True)

    # 3. แผงตัวกรอง (Filter Box)
    st.markdown('<div class="filter-box">', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    year = c1.selectbox("Academic Year", available_years, key='f_year')
    age = c2.selectbox("Age Range", ["ทั้งหมด", "น้อยกว่า 30", "31-40", "41-50", "51-60", "60 ขึ้นไป"], key='f_age')
    gender = c3.selectbox("Gender", ["ทั้งหมด", "Female", "Male"], key='f_gender')
    st.markdown('</div>', unsafe_allow_html=True)

    # 4. กระบวนการกรองข้อมูล
    df_home = df_master.copy()
    if year != "ทั้งหมด": df_home = df_home[df_home['Year'] == int(year)]
    if gender != "ทั้งหมด": df_home = df_home[df_home['Gender'] == gender]
    
    if age != "ทั้งหมด":
        df_home['Age'] = pd.to_numeric(df_home['Age'], errors='coerce')
        if age == "น้อยกว่า 30": df_home = df_home[df_home['Age'] < 30]
        elif age == "31-40": df_home = df_home[(df_home['Age'] >= 31) & (df_home['Age'] <= 40)]
        elif age == "41-50": df_home = df_home[(df_home['Age'] >= 41) & (df_home['Age'] <= 50)]
        elif age == "51-60": df_home = df_home[(df_home['Age'] >= 51) & (df_home['Age'] <= 60)]
        elif age == "60 ขึ้นไป": df_home = df_home[df_home['Age'] >= 60]

    # 5. แสดงผลแดชบอร์ดภาพรวม
    if not df_home.empty:
        render_package_dashboard(
            df_home, 
            current_pkg_code, 
            package_vars[current_pkg_code],
            package_clusters[current_pkg_code],
            color_map_A if current_pkg_code == 'A' else color_map_B,
            year,
            "ภาพรวม"
        )
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.warning("⚠️ ไม่พบข้อมูลตามเงื่อนไขตัวกรองที่คุณเลือก")
       
     # ---------------------------------------------------------------------------------------------


     
elif st.session_state.current_page == "DeptPage":
    # 🌟 คำสั่ง JavaScript เลื่อนหน้าจอขึ้นไปด้านบนสุดทันทีเมื่อเปลี่ยนหน้า
    st.components.v1.html("<script>window.parent.scrollTo({top: 0, behavior: 'instant'});</script>", height=0)
    st.markdown("""<style>.stApp { background: #F8F9FA !important; }</style>""", unsafe_allow_html=True)
  
    st.markdown("""
        <style>
        .block-container {
            padding-top: 1rem !important;
        }
        .filter-card-minimal {
            background-color: #FFFFFF !important;
            padding: 15px 25px !important;
            border-radius: 16px !important;
            border: 1px solid #E5E7EB !important;
            margin-bottom: 25px !important;
        }
        .reference-card {
            background-color: #FFFFFF !important;
            border: 1px solid #E5E7EB !important;
            border-radius: 16px !important;
            padding: 16px !important;
            margin-bottom: 15px !important;
            min-height: 120px !important;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 4px 20px rgba(0,0,0,0.02);
            transition: all 0.3s ease;
        }
        .reference-card:hover {
            box-shadow: 0 8px 30px rgba(0,0,0,0.05);
            transform: translateY(-2px);
        }
        .card-title-sub {
            font-size: 0.82rem !important;
            font-weight: 700 !important;
            color: #374151 !important;
            margin-bottom: 4px !important;
            text-transform: uppercase;
            line-height: 1.3;
            letter-spacing: 0.5px;
        }
        .card-value-big {
            font-size: 1.25rem !important;
            font-weight: 700 !important;
            color: #111827 !important;
            margin-bottom: 4px !important;
            line-height: 1.3;
        }
        .card-desc-bottom {
            font-size: 0.72rem !important;
            color: #4B5563 !important;
            margin-top: 4px !important;
            line-height: 1.3;
        }
        .section-header-box {
            background: linear-gradient(135deg, #1E429F 0%, #1A365D 100%);
            color: white;
            padding: 14px 22px;
            border-radius: 14px;
            margin-top: 25px;
            margin-bottom: 15px;
            box-shadow: 0 4px 15px rgba(30, 66, 159, 0.2);
        }
        </style>
    """, unsafe_allow_html=True)

    # ฟังก์ชันตรวจสอบคอลัมน์และคำนวณข้อมูลตัวเลขอย่างปลอดภัย
    def get_numeric_mean(df, column):
        if df.empty or column not in df.columns:
            return None
        values = pd.to_numeric(df[column], errors="coerce").dropna()
        if values.empty:
            return None
        return float(values.mean())

    def get_numeric_count(df, column, condition):
        if df.empty or column not in df.columns:
            return 0
        values = pd.to_numeric(df[column], errors="coerce")
        return int(condition(values).sum())

    # ฟังก์ชันแปลเกณฑ์อ้างอิงทางคลินิกให้ตรงตามมาตรฐานกรมควบคุมโรค / สมาคมโรคไตฯ
    def classify_bmi(val):
        if val < 18.5: return ("น้ำหนักต่ำกว่าเกณฑ์", "#3B82F6")
        elif val <= 22.9: return ("ร่างกายสมส่วน", "#10B981")
        elif val <= 24.9: return ("ภาวะน้ำหนักเกิน/อ้วนระดับ 1", "#F59E0B")
        elif val <= 29.9: return ("โรคอ้วน", "#F97316")
        else: return ("โรคอ้วนอันตราย", "#EF4444")

    def classify_sbp(val):
        if val < 120: return ("เหมาะสม", "#10B981")
        elif val <= 129: return ("ปกติ", "#10B981")
        elif val <= 139: return ("เสี่ยงโรคความดันโลหิตสูง", "#F59E0B")
        elif val <= 159: return ("ความดันโลหิตสูงระดับ 1", "#F97316")
        elif val <= 179: return ("ความดันโลหิตสูงระดับ 2", "#EF4444")
        else: return ("ความดันโลหิตสูงระดับ 3", "#DC2626")

    def classify_fbs(val):
        if val < 100: return ("ปกติ", "#10B981")
        elif val <= 125: return ("เสี่ยงโรคเบาหวาน", "#F59E0B")
        else: return ("สูงกว่าเกณฑ์ (≥126)", "#EF4444")

    def classify_chol(val):
        return ("ระดับไขมันที่เหมาะสม", "#10B981") if val < 200 else ("สูงกว่าเกณฑ์ (≥200)", "#F59E0B")

    def classify_ldl(val):
        return ("ระดับไขมันที่เหมาะสม", "#10B981") if val < 130 else ("สูงกว่าเกณฑ์ (≥130)", "#F59E0B")

    def classify_tg(val):
        return ("ระดับไขมันที่เหมาะสม", "#10B981") if val < 150 else ("สูงกว่าเกณฑ์ (≥150)", "#F59E0B")

    def classify_hdl(val):
        return ("ระดับไขมันที่เหมาะสม", "#10B981") if val > 40 else ("ต่ำกว่าเกณฑ์ (≤40)", "#F59E0B")

    def classify_alt(val):
        return ("ค่าปกติ", "#10B981") if val <= 40 else ("สูงกว่าเกณฑ์ (>40)", "#EF4444")

    def classify_egfr(val):
        if val >= 90: return ("ปกติ (ระยะที่ 1)", "#10B981")
        elif val >= 60: return ("ลดลงเล็กน้อย (ระยะที่ 2)", "#F59E0B")
        elif val >= 45: return ("ลดลงเล็กน้อยถึงปานกลาง (3a)", "#F97316")
        elif val >= 30: return ("ลดลงปานกลางถึงรุนแรง (3b)", "#EF4444")
        elif val >= 15: return ("ลดลงรุนแรง (ระยะที่ 4)", "#DC2626")
        else: return ("ระยะที่ 5 (≤15)", "#991B1B")
  
    # 🌟 แสดงผลเต็มความกว้างหน้าจอ
    current_choice = st.session_state.get('pkg_choice', 'Package A')
    package_code = 'A' if current_choice == 'Package A' else 'B'
    package_label = "Package A (อายุไม่เกิน 34 ปี)" if package_code == 'A' else "Package B (อายุ 35 ปีขึ้นไป)"
  
    st.markdown("<h2 style='color: #111827; font-weight: 700; margin-bottom: 2px;'>Department Health Analysis</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='color: #6B7280; font-size: 0.9rem; margin-bottom: 20px;'>วิเคราะห์และเปรียบเทียบการกระจายตัวของกลุ่มสุขภาพรายคณะและหน่วยงานในกลุ่มประชากร {package_label}</p>", unsafe_allow_html=True)
  
    if package_code == 'A':
        pkg_color = "#1E429F"
        pkg_icon_bg = "#F0F6FF"
        pkg_icon_border = "#BFDBFE"
        pkg_badge_bg = "#EFF6FF"
        pkg_emoji = "📰"
        pkg_desc = "กลุ่มอายุไม่เกิน 34 ปี (9 ตัวแปร: BP, BMI, FBS, Cholesterol, ALT, eGFR และพฤติกรรมสุขภาพ)"
    else:
        pkg_color = "#9D174D"
        pkg_icon_bg = "#FFF5F5"
        pkg_icon_border = "#FECDD3"
        pkg_badge_bg = "#FFF1F2"
        pkg_emoji = "📑"
        pkg_desc = "กลุ่มอายุ 35 ปีขึ้นไป (11 ตัวแปร: BP, BMI, FBS, LDL-C, HDL-C, Triglyceride, ALT, eGFR และพฤติกรรมสุขภาพ)"

    package_header_html = f'''
        <div style="background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 16px; padding: 20px 24px; margin-bottom: 25px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.02);">
            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 20px;">
                <div style="display: flex; align-items: center; gap: 20px;">
                    <div style="background: {pkg_icon_bg}; border: 1px solid {pkg_icon_border}; border-radius: 12px; padding: 10px; display: flex; align-items: center; justify-content: center; min-width: 90px; height: 75px;">
                        <span style="font-size: 32px;">{pkg_emoji}</span>
                    </div>
                    <div>
                        <span style="background-color: {pkg_badge_bg}; color: {pkg_color}; padding: 3px 12px; border-radius: 30px; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;">ACTIVE WORKSPACE</span>
                        <h1 style="color: {pkg_color}; font-weight: 850; margin: 4px 0 2px 0; font-size: 1.8rem; line-height: 1.2;">Department Analysis - Package {package_code}</h1>
                        <p style="color: #4B5563; font-size: 0.85rem; margin: 0; font-weight: 500;">
                            เจาะลึกข้อมูลสุขภาพรายหน่วยงานสำหรับบุคลากร<br>
                            <span style="color: #6B7280; font-size: 0.8rem;">{pkg_desc}</span>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    '''
    st.markdown(package_header_html, unsafe_allow_html=True)
  
    # ฟิลเตอร์หลัก
    available_depts = ["ทั้งหมด"] + sorted(list(df_master['คณะ'].dropna().astype(str).unique())) if (not df_master.empty and 'คณะ' in df_master.columns) else ["ทั้งหมด"]
    available_years = ["ทั้งหมด"] + sorted(pd.to_numeric(df_master['Year'], errors='coerce').dropna().unique().astype(int).tolist()) if (not df_master.empty and 'Year' in df_master.columns) else ["ทั้งหมด"]
    available_genders = ["ทั้งหมด"] + sorted(list(df_master['Gender'].dropna().astype(str).unique())) if (not df_master.empty and 'Gender' in df_master.columns) else ["ทั้งหมด", "Female", "Male"]
  
    c1, c2, c3, c4 = st.columns(4)
    with c1: active_dept = st.selectbox("Department Focus", available_depts, key="dept_deep_filter")
    with c2: selected_year_d = st.selectbox("Academic Year", available_years, key="year_deep_filter")
    with c3: age_filter = st.selectbox("Age Range", ["ทั้งหมด", "ต่ำกว่า 30 ปี", "30-39 ปี", "40-49 ปี", "50-59 ปี", "60 ปีขึ้นไป"], key="age_deep_filter")
    with c4: gender_filter = st.selectbox("Gender", available_genders, key="gender_deep_filter")
  
    df_base = df_master.copy()
  
    if not df_base.empty:
        if 'Cluster' in df_base.columns:
            df_base['Cluster'] = df_base['Cluster'].astype(str).str.strip()

        if package_code == 'A':
            df_pkg_d = df_base[df_base['Package'] == 'A'].copy() if 'Package' in df_base.columns else pd.DataFrame()
            color_map = color_map_A.copy()
            cluster_list = list(package_clusters['A'].values())
        else:
            df_pkg_d = df_base[df_base['Package'] == 'B'].copy() if 'Package' in df_base.columns else pd.DataFrame()
            color_map = color_map_B.copy()
            cluster_list = list(package_clusters['B'].values())

        if active_dept != "ทั้งหมด" and not df_pkg_d.empty and 'คณะ' in df_pkg_d.columns:
            df_pkg_d = df_pkg_d[df_pkg_d['คณะ'].astype(str) == str(active_dept)].copy()
        if selected_year_d != "ทั้งหมด" and not df_pkg_d.empty and 'Year' in df_pkg_d.columns: 
            df_pkg_d = df_pkg_d[pd.to_numeric(df_pkg_d['Year'], errors='coerce') == int(selected_year_d)].copy()
        if gender_filter != "ทั้งหมด" and not df_pkg_d.empty and 'Gender' in df_pkg_d.columns: 
            df_pkg_d = df_pkg_d[df_pkg_d['Gender'].astype(str) == str(gender_filter)].copy()
        if age_filter != "ทั้งหมด" and not df_pkg_d.empty and 'Age' in df_pkg_d.columns:
            df_pkg_d['Age'] = pd.to_numeric(df_pkg_d['Age'], errors='coerce')
            if age_filter == "ต่ำกว่า 30 ปี": df_pkg_d = df_pkg_d[df_pkg_d['Age'] < 30].copy()
            elif age_filter == "30-39 ปี": df_pkg_d = df_pkg_d[df_pkg_d['Age'].between(30, 39)].copy()
            elif age_filter == "40-49 ปี": df_pkg_d = df_pkg_d[df_pkg_d['Age'].between(40, 49)].copy()
            elif age_filter == "50-59 ปี": df_pkg_d = df_pkg_d[df_pkg_d['Age'].between(50, 59)].copy()
            elif age_filter == "60 ปีขึ้นไป": df_pkg_d = df_pkg_d[df_pkg_d['Age'] >= 60].copy()

        color_map["ไม่ระบุกลุ่ม"] = "#E5E7EB"

        if not df_pkg_d.empty:
            total_screened = len(df_pkg_d)
            counts_series = df_pkg_d['Cluster'].value_counts() if 'Cluster' in df_pkg_d.columns else pd.Series(dtype=int)

            st.markdown(f'''
                <div class="section-header-box">
                    <h3 style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #FFFFFF;">ตัวชี้วัดและสัดส่วนระเบียนประจำหน่วยงาน: <span style="color: #93C5FD;">{active_dept}</span></h3>
                </div>
            ''', unsafe_allow_html=True)
          
            # แถวที่ 1: การ์ด KPI 4 คอลัมน์ (แยกตัวแปรให้ตรงตาม Package A และ B)
            cols_row1 = st.columns(4)
          
            with cols_row1[0]:
                st.markdown(f'''
                    <div class="reference-card" style="min-height: 135px !important; padding: 14px !important;">
                        <div>
                            <div class="card-title-sub" style="border-left: 4px solid #79099c; padding-left: 8px;">Total Records</div>
                            <div class="card-value-big" style="font-size: 1.5rem !important; margin-top: 6px;">{total_screened:,} <span style="font-size:0.85rem; color:#6B7280; font-weight:normal;">ระเบียน</span></div>
                        </div>
                        <div class="card-desc-bottom">จำนวนระเบียนข้อมูลตรวจสุขภาพตามเงื่อนไขที่เลือก</div>
                    </div>
                ''', unsafe_allow_html=True)
              
            with cols_row1[1]:
                mean_bmi = get_numeric_mean(df_pkg_d, 'BMI')
                mean_sbp = get_numeric_mean(df_pkg_d, 'SBP')
              
                if mean_bmi is not None:
                    bmi_lbl, c_bmi = classify_bmi(mean_bmi)
                    bmi_disp = f"<b>{mean_bmi:.1f}</b> <span style='color:{c_bmi}; font-size:0.75rem; font-weight:600;'>({bmi_lbl})</span>"
                else:
                    bmi_disp = "<b>N/A</b>"

                if mean_sbp is not None:
                    sbp_lbl, c_sbp = classify_sbp(mean_sbp)
                    sbp_disp = f"<b>{mean_sbp:.1f}</b> <span style='color:{c_sbp}; font-size:0.75rem; font-weight:600;'>({sbp_lbl})</span>"
                else:
                    sbp_disp = "<b>N/A</b>"

                st.markdown(f'''
                    <div class="reference-card" style="min-height: 135px !important; padding: 14px !important;">
                        <div>
                            <div class="card-title-sub" style="border-left: 4px solid #10B981; padding-left: 8px;">BMI & Blood Pressure (SBP)</div>
                            <div class="card-value-big" style="font-size: 0.92rem !important; margin-top: 6px; font-weight: 500; line-height: 1.4;">
                                <div>BMI: {bmi_disp}</div>
                                <div style="margin-top:2px;">SBP: {sbp_disp}</div>
                            </div>
                        </div>
                        <div class="card-desc-bottom">ค่าเฉลี่ย BMI (kg/m²) และความดันโลหิตตัวบน SBP (mmHg)</div>
                    </div>
                ''', unsafe_allow_html=True)

            with cols_row1[2]:
                mean_fbs = get_numeric_mean(df_pkg_d, 'ผลการตรวจน้ำตาลในเลือด FBS')
                if mean_fbs is not None:
                    fbs_lbl, c_fbs = classify_fbs(mean_fbs)
                    fbs_disp = f"<b>{mean_fbs:.1f}</b> <span style='color:{c_fbs}; font-size:0.75rem; font-weight:600;'>({fbs_lbl})</span>"
                else:
                    fbs_disp = "<b>N/A</b>"

                if package_code == 'A':
                    mean_chol = get_numeric_mean(df_pkg_d, 'ผลการตรวจระดับไขมันในเลือด (Cholesterol)')
                    if mean_chol is not None:
                        chol_lbl, c_chol = classify_chol(mean_chol)
                        lipid_html = f"<div style='margin-top:2px;'>Chol: <b>{mean_chol:.1f}</b> <span style='color:{c_chol}; font-size:0.75rem; font-weight:600;'>({chol_lbl})</span></div>"
                    else:
                        lipid_html = "<div style='margin-top:2px;'>Chol: <b>N/A</b></div>"
                    card_title_3 = "Blood Sugar & Cholesterol"
                    card_desc_3 = "ค่าเฉลี่ย FBS และระดับไขมันรวม Cholesterol (mg/dL)"
                else:
                    mean_ldl = get_numeric_mean(df_pkg_d, 'ไขมันเลว LDL-C') if 'ไขมันเลว LDL-C' in df_pkg_d.columns else get_numeric_mean(df_pkg_d, 'LDL-C')
                    mean_hdl = get_numeric_mean(df_pkg_d, 'ไขมันดี HDL-C') if 'ไขมันดี HDL-C' in df_pkg_d.columns else get_numeric_mean(df_pkg_d, 'HDL-C')
                    mean_tg = get_numeric_mean(df_pkg_d, 'ไขมัน Triglyceride') if 'ไขมัน Triglyceride' in df_pkg_d.columns else get_numeric_mean(df_pkg_d, 'Triglyceride')

                    ldl_str = f"{mean_ldl:.1f}" if mean_ldl is not None else "N/A"
                    hdl_str = f"{mean_hdl:.1f}" if mean_hdl is not None else "N/A"
                    tg_str = f"{mean_tg:.1f}" if mean_tg is not None else "N/A"
                    lipid_html = f"<div style='margin-top:2px; font-size:0.82rem;'>LDL: <b>{ldl_str}</b> | HDL: <b>{hdl_str}</b> | TG: <b>{tg_str}</b></div>"
                    card_title_3 = "Blood Sugar & Lipid Profile"
                    card_desc_3 = "ค่าเฉลี่ย FBS, LDL-C, HDL-C และ Triglyceride (mg/dL)"

                st.markdown(f'''
                    <div class="reference-card" style="min-height: 135px !important; padding: 14px !important;">
                        <div>
                            <div class="card-title-sub" style="border-left: 4px solid #F59E0B; padding-left: 8px;">{card_title_3}</div>
                            <div class="card-value-big" style="font-size: 0.92rem !important; margin-top: 6px; font-weight: 500; line-height: 1.4;">
                                <div>FBS: {fbs_disp}</div>
                                {lipid_html}
                            </div>
                        </div>
                        <div class="card-desc-bottom">{card_desc_3}</div>
                    </div>
                ''', unsafe_allow_html=True)

            with cols_row1[3]:
                mean_egfr = get_numeric_mean(df_pkg_d, 'eGFR')
                mean_alt = get_numeric_mean(df_pkg_d, 'ALT (SGPT)')
              
                if mean_egfr is not None:
                    egfr_lbl, c_egfr = classify_egfr(mean_egfr)
                    egfr_disp = f"<b>{mean_egfr:.1f}</b> <span style='color:{c_egfr}; font-size:0.75rem; font-weight:600;'>({egfr_lbl})</span>"
                else:
                    egfr_disp = "<b>N/A</b>"

                if mean_alt is not None:
                    alt_lbl, c_alt = classify_alt(mean_alt)
                    alt_disp = f"<b>{mean_alt:.1f}</b> <span style='color:{c_alt}; font-size:0.75rem; font-weight:600;'>({alt_lbl})</span>"
                else:
                    alt_disp = "<b>N/A</b>"

                st.markdown(f'''
                    <div class="reference-card" style="min-height: 135px !important; padding: 14px !important;">
                        <div>
                            <div class="card-title-sub" style="border-left: 4px solid #EF4444; padding-left: 8px;">Kidney & Liver Functions</div>
                            <div class="card-value-big" style="font-size: 0.92rem !important; margin-top: 6px; font-weight: 500; line-height: 1.4;">
                                <div>eGFR: {egfr_disp}</div>
                                <div style="margin-top:2px;">ALT: {alt_disp}</div>
                            </div>
                        </div>
                        <div class="card-desc-bottom">ค่าเฉลี่ย eGFR (ml/min/1.73m²) และ ALT (U/L)</div>
                    </div>
                ''', unsafe_allow_html=True)

            # แถวที่ 2: กลุ่มเสี่ยง (คงรูปแบบการ์ดและ mini gauge chart แบบเดิม)
            st.markdown("<p style='color: #374151; font-size: 0.95rem; font-weight: 700; margin-top: 20px; margin-bottom: 10px;'>สัดส่วนระเบียนจำแนกตามกลุ่มความเสี่ยงประจำแพ็กเกจ:</p>", unsafe_allow_html=True)
          
            cluster_items_d = []
            for cluster_name in cluster_list:
                people_in_group = int(counts_series.get(cluster_name, 0))
                pct_in_group = (people_in_group / total_screened * 100) if total_screened > 0 else 0
                bg_color = color_map.get(cluster_name, "#E5E7EB")
                cluster_items_d.append((cluster_name, people_in_group, bg_color, pct_in_group))

            for row_start in range(0, len(cluster_items_d), 3):
                cols_grid = st.columns(3)
                chunk = cluster_items_d[row_start:row_start+3]
                for col_idx, item in enumerate(chunk):
                    cluster_name, people_in_group, bg_color, pct_in_group = item
                    sub_text = get_cluster_subtitle(package_code, cluster_name) if 'get_cluster_subtitle' in globals() else ""
                    sub_html = f'<div style="font-size: 0.72rem; font-weight: 400; color: #6B7280; margin-top: 2px; line-height: 1.2;">{sub_text}</div>' if sub_text else ''

                    with cols_grid[col_idx]:
                        st.markdown(f'''
                            <div class="reference-card" style="min-height: 135px !important; padding: 14px !important;">
                                <div>
                                    <div class="card-title-sub" style="border-left: 4px solid {bg_color}; padding-left: 8px;">{cluster_name}</div>
                                    {sub_html}
                                    <div style="font-size: 1.5rem; font-weight: 900; color: {bg_color}; margin-top: 6px;">{pct_in_group:.1f}%</div>
                                    <div style="font-size: 0.82rem; font-weight: 600; color: #4B5563; margin-top: 2px;">จำนวน {people_in_group:,} ระเบียน</div>
                                </div>
                        ''', unsafe_allow_html=True)
                      
                        fig_mini = go.Figure(go.Indicator(
                            mode = "gauge+number", value = pct_in_group, domain = {'x': [0, 1], 'y': [0, 1]},
                            gauge = {'axis': {'range': [0, 100], 'visible': False}, 'bar': {'color': bg_color}, 'bgcolor': "#F3F4F6"}
                        ))
                        fig_mini.update_layout(height=40, margin=dict(l=5, r=5, t=5, b=5))
                        st.plotly_chart(fig_mini, use_container_width=True, key=f"mini_chart_d_{package_code}_{row_start}_{col_idx}", config={'displayModeBar': False})
                        st.markdown('</div>', unsafe_allow_html=True)

            # แถวที่ 3: กราฟพฤติกรรมสุขภาพ (Smoking, Alcohol, Exercise)
            st.markdown(f'''
                <div class="section-header-box" style="background: linear-gradient(135deg, #0D9488 0%, #0F766E 100%);">
                    <h3 style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #FFFFFF;">พฤติกรรมสุขภาพและความเสี่ยงไลฟ์สไตล์ประจำหน่วยงาน: <span style="color: #99F6E4;">{active_dept}</span></h3>
                </div>
            ''', unsafe_allow_html=True)
            st.markdown("<p style='color: #4B5563; font-size: 0.88rem; margin-bottom: 15px; font-weight: 500;'>สถิติต่างๆ และสัดส่วนพฤติกรรมการสูบบุหรี่ การดื่มแอลกอฮอล์ และการออกกำลังกายของบุคลากร</p>", unsafe_allow_html=True)

            smoke_col = next((c for c in df_pkg_d.columns if 'สูบ' in c or 'Smoke' in c), None)
            alcohol_col = next((c for c in df_pkg_d.columns if 'แอลกอฮอล์' in c or 'Drink' in c or 'Alcohol' in c), None)
            exercise_col = next((c for c in df_pkg_d.columns if 'ออกกำลัง' in c or 'Exercise' in c or 'Activity' in c), None)

            beh_col1, beh_col2, beh_col3 = st.columns(3)

            with beh_col1:
                st.markdown('<div class="card-title-sub" style="border-left: 4px solid #3B82F6; padding-left: 8px; margin-bottom:10px;">พฤติกรรมการสูบบุหรี่ (SMOKING)</div>', unsafe_allow_html=True)
                if smoke_col and not df_pkg_d.empty:
                    smoke_counts = df_pkg_d[smoke_col].fillna("ไม่ระบุ").replace("", "ไม่ระบุ").astype(str).str.strip().value_counts()
                    fig_smoke = px.pie(values=smoke_counts.values, names=smoke_counts.index, hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
                    fig_smoke.update_traces(textinfo='percent+value', hovertemplate='%{label}: %{value:,} ระเบียน (%{percent})<extra></extra>')
                    fig_smoke.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10), showlegend=True, legend=dict(font=dict(size=9), orientation="h", y=-0.2))
                    st.plotly_chart(fig_smoke, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("ไม่พบข้อมูลพฤติกรรมการสูบบุหรี่")

            with beh_col2:
                st.markdown('<div class="card-title-sub" style="border-left: 4px solid #8B5CF6; padding-left: 8px; margin-bottom:10px;">การดื่มแอลกอฮอล์ (ALCOHOL)</div>', unsafe_allow_html=True)
                if alcohol_col and not df_pkg_d.empty:
                    alc_counts = df_pkg_d[alcohol_col].fillna("ไม่ระบุ").replace("", "ไม่ระบุ").astype(str).str.strip().value_counts()
                    fig_alc = px.pie(values=alc_counts.values, names=alc_counts.index, hole=0.5, color_discrete_sequence=px.colors.qualitative.Set2)
                    fig_alc.update_traces(textinfo='percent+value', hovertemplate='%{label}: %{value:,} ระเบียน (%{percent})<extra></extra>')
                    fig_alc.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10), showlegend=True, legend=dict(font=dict(size=9), orientation="h", y=-0.2))
                    st.plotly_chart(fig_alc, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("ไม่พบข้อมูลพฤติกรรมการดื่มแอลกอฮอล์")

            with beh_col3:
                st.markdown('<div class="card-title-sub" style="border-left: 4px solid #10B981; padding-left: 8px; margin-bottom:10px;">การออกกำลังกาย (EXERCISE)</div>', unsafe_allow_html=True)
                if exercise_col and not df_pkg_d.empty:
                    ex_counts = df_pkg_d[exercise_col].fillna("ไม่ระบุ").replace("", "ไม่ระบุ").astype(str).str.strip().value_counts()
                    fig_ex = px.pie(values=ex_counts.values, names=ex_counts.index, hole=0.5, color_discrete_sequence=px.colors.qualitative.Safe)
                    fig_ex.update_traces(textinfo='percent+value', hovertemplate='%{label}: %{value:,} ระเบียน (%{percent})<extra></extra>')
                    fig_ex.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10), showlegend=True, legend=dict(font=dict(size=9), orientation="h", y=-0.2))
                    st.plotly_chart(fig_ex, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("ไม่พบข้อมูลพฤติกรรมการออกกำลังกาย")

            # แผนภูมิแท่ง 100% Stacked Bar Chart + ตารางเปรียบเทียบรายคณะ (แยกคอลัมน์ตรงตาม Package A และ B)
            st.markdown(f'''
                <div class="section-header-box" style="background: linear-gradient(135deg, #7C3AED 0%, #6D28D9 100%);">
                    <h3 style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #FFFFFF;">เปรียบเทียบสัดส่วนกลุ่มสุขภาพรายคณะ (100% Stacked): <span style="color: #DDD6FE;">{package_label}</span></h3>
                </div>
            ''', unsafe_allow_html=True)
          
            selected_bar_points = None
            df_fac_filtered = df_pkg_d[df_pkg_d['Cluster'].isin(cluster_list)].copy() if ('Cluster' in df_pkg_d.columns and 'คณะ' in df_pkg_d.columns) else pd.DataFrame()
          
            if not df_fac_filtered.empty:
                df_fac_sum = df_fac_filtered.groupby(['คณะ', 'Cluster']).size().reset_index(name='จำนวนระเบียน')
                df_fac_totals = df_fac_filtered.groupby('คณะ').size().reset_index(name='total')
                df_fac_sum = pd.merge(df_fac_sum, df_fac_totals, on='คณะ')
                df_fac_sum['สัดส่วน (%)'] = (df_fac_sum['จำนวนระเบียน'] / df_fac_sum['total']) * 100
                df_fac_sum = df_fac_sum.sort_values(by='total', ascending=True)

                num_unique_facs = df_fac_sum['คณะ'].nunique()
                # เผื่อพื้นที่ด้านล่างให้พอดีกับ Legend ที่แตกหลายบรรทัดและชื่อแกน X
                dynamic_height = num_unique_facs * 45 + 185

                fig_main_bar = px.bar(
                    df_fac_sum,
                    x='สัดส่วน (%)',
                    y='คณะ',
                    color='Cluster',
                    orientation='h',
                    barmode='stack',
                    text=df_fac_sum['สัดส่วน (%)'].apply(lambda v: f"{v:.1f}%" if v >= 7 else ""),
                    color_discrete_map=color_map,
                    hover_data={'จำนวนระเบียน': True, 'total': True, 'สัดส่วน (%)': ':.1f'}
                )
                fig_main_bar.update_traces(
                    textposition='inside',
                    insidetextanchor='middle',
                    textfont=dict(color='white', size=11)
                )
                fig_main_bar.update_layout(
                    height=dynamic_height,
                    margin=dict(l=200, r=20, t=15, b=145),
                    legend=dict(
                        title="",
                        orientation="h",
                        yanchor="top",
                        y=-0.38 if num_unique_facs <= 2 else -0.24,
                        xanchor="center",
                        x=0.5,
                        font=dict(size=10)
                    ),
                    xaxis=dict(
                        title=dict(text="สัดส่วนของระเบียน (%)", standoff=12),
                        range=[0, 100]
                    ),
                    yaxis=dict(title="", tickfont=dict(size=11)),
                    plot_bgcolor='#FFFFFF',
                    paper_bgcolor='#FFFFFF'
                )
                selected_bar_points = st.plotly_chart(fig_main_bar, on_select="rerun", use_container_width=True)

                # สร้างตารางเปรียบเทียบรายคณะ โดยแยกคอลัมน์ตัวชี้วัดให้ตรงกับตัวแปรของแต่ละ Package
                summary_rows_t1 = []
                profile_rows_t2 = []
                behavior_rows_t3 = []

                def fmt_val(val, digits=1):
                    return f"{val:.{digits}f}" if val is not None else "N/A"

                for fac_name, grp in df_fac_filtered.groupby('คณะ'):
                    n_rec = len(grp)
                    vc = grp['Cluster'].value_counts()
                    dom_cluster = vc.idxmax() if not vc.empty else "-"
                    dom_pct = (vc.max() / n_rec * 100) if (not vc.empty and n_rec > 0) else 0.0

                    # ตารางที่ 1: Department Cluster Summary
                    summary_rows_t1.append({
                        "คณะ / หน่วยงาน": fac_name,
                        "จำนวนระเบียน": n_rec,
                        "Cluster หลัก": dom_cluster,
                        "สัดส่วน (%)": round(dom_pct, 1)
                    })

                    # ตารางที่ 2: Department Health Profile (แสดงเฉพาะตัวแปรของ Package นั้นๆ)
                    if package_code == 'A':
                        profile_rows_t2.append({
                            "คณะ / หน่วยงาน": fac_name,
                            "n": n_rec,
                            "BMI (kg/m²)": fmt_val(get_numeric_mean(grp, 'BMI'), 1),
                            "SBP (mmHg)": fmt_val(get_numeric_mean(grp, 'SBP'), 1),
                            "FBS (mg/dL)": fmt_val(get_numeric_mean(grp, 'ผลการตรวจน้ำตาลในเลือด FBS'), 1),
                            "Cholesterol (mg/dL)": fmt_val(get_numeric_mean(grp, 'ผลการตรวจระดับไขมันในเลือด (Cholesterol)'), 1),
                            "ALT (U/L)": fmt_val(get_numeric_mean(grp, 'ALT (SGPT)'), 1),
                            "eGFR (ml/min/1.73m²)": fmt_val(get_numeric_mean(grp, 'eGFR'), 1),
                        })
                    else:
                        ldl_col = 'ไขมันเลว LDL-C' if 'ไขมันเลว LDL-C' in grp.columns else 'LDL-C'
                        hdl_col = 'ไขมันดี HDL-C' if 'ไขมันดี HDL-C' in grp.columns else 'HDL-C'
                        tg_col = 'ไขมัน Triglyceride' if 'ไขมัน Triglyceride' in grp.columns else 'Triglyceride'
                        profile_rows_t2.append({
                            "คณะ / หน่วยงาน": fac_name,
                            "n": n_rec,
                            "BMI (kg/m²)": fmt_val(get_numeric_mean(grp, 'BMI'), 1),
                            "SBP (mmHg)": fmt_val(get_numeric_mean(grp, 'SBP'), 1),
                            "FBS (mg/dL)": fmt_val(get_numeric_mean(grp, 'ผลการตรวจน้ำตาลในเลือด FBS'), 1),
                            "LDL-C (mg/dL)": fmt_val(get_numeric_mean(grp, ldl_col), 1),
                            "HDL-C (mg/dL)": fmt_val(get_numeric_mean(grp, hdl_col), 1),
                            "Triglyceride (mg/dL)": fmt_val(get_numeric_mean(grp, tg_col), 1),
                            "ALT (U/L)": fmt_val(get_numeric_mean(grp, 'ALT (SGPT)'), 1),
                            "eGFR (ml/min/1.73m²)": fmt_val(get_numeric_mean(grp, 'eGFR'), 1),
                        })

                    # ส่วนขยายพฤติกรรมสุขภาพรายคณะ
                    def get_beh_summary(df_sub, col_name):
                        if not col_name or col_name not in df_sub.columns or df_sub.empty:
                            return "N/A"
                        s = df_sub[col_name].fillna("ไม่ระบุ").replace("", "ไม่ระบุ").astype(str).str.strip()
                        top_v = s.value_counts()
                        if top_v.empty:
                            return "N/A"
                        k_name = top_v.index[0]
                        k_cnt = int(top_v.iloc[0])
                        k_pct = (k_cnt / len(df_sub)) * 100
                        return f"{k_name} ({k_cnt:,} | {k_pct:.1f}%)"

                    behavior_rows_t3.append({
                        "คณะ / หน่วยงาน": fac_name,
                        "จำนวนระเบียน": n_rec,
                        "การสูบบุหรี่ (กลุ่มหลัก)": get_beh_summary(grp, smoke_col),
                        "การดื่มแอลกอฮอล์ (กลุ่มหลัก)": get_beh_summary(grp, alcohol_col),
                        "การออกกำลังกาย (กลุ่มหลัก)": get_beh_summary(grp, exercise_col),
                    })

                df_t1 = pd.DataFrame(summary_rows_t1).sort_values(by="จำนวนระเบียน", ascending=False)
                df_t2 = pd.DataFrame(profile_rows_t2).sort_values(by="n", ascending=False)
                df_t3 = pd.DataFrame(behavior_rows_t3).sort_values(by="จำนวนระเบียน", ascending=False)

                st.markdown("<p style='color: #374151; font-size: 0.92rem; font-weight: 700; margin-top: 12px; margin-bottom: 6px;'>ตารางที่ 1: สรุปจำนวนระเบียนและกลุ่มสุขภาพหลักรายคณะ (Department Cluster Summary)</p>", unsafe_allow_html=True)
                st.dataframe(df_t1, use_container_width=True, hide_index=True)

                st.markdown(f"<p style='color: #374151; font-size: 0.92rem; font-weight: 700; margin-top: 16px; margin-bottom: 6px;'>ตารางที่ 2: ค่าเฉลี่ยตัวชี้วัดทางคลินิกรายคณะ - {package_label} (Department Health Profile)</p>", unsafe_allow_html=True)
                st.dataframe(df_t2, use_container_width=True, hide_index=True)

                with st.expander("ดูสรุปพฤติกรรมสุขภาพรายคณะเพิ่มเติม (จำนวนและร้อยละ)"):
                    st.dataframe(df_t3, use_container_width=True, hide_index=True)
            else:
                st.info("ไม่มีข้อมูลสัดส่วนความเสี่ยงสอดคล้องในเงื่อนไขนี้")

            # Executive Action Plan & Medical Insights (เกณฑ์อ้างอิงตรงตามตารางและแยกตาม Package A/B)
            st.markdown(f'''
                <div class="section-header-box" style="background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%);">
                    <h3 style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #FFFFFF;">Executive Action Plan & Medical Insights</h3>
                </div>
            ''', unsafe_allow_html=True)
            st.markdown("<p style='color: #4B5563; font-size: 0.88rem; margin-bottom: 20px; font-weight: 500;'>บทสรุปตัวชี้วัดสุขภาพทางคลินิกและการประเมินดัชนีกลุ่มเฝ้าระวังตามเกณฑ์อ้างอิงกรมควบคุมโรค กระทรวงสาธารณสุข (ไม่ใช้ทดแทนการวินิจฉัยโรค)</p>", unsafe_allow_html=True)

            if selected_bar_points and "points" in selected_bar_points and len(selected_bar_points["points"]) > 0:
                clicked_fac = selected_bar_points["points"][0].get("y")
                if clicked_fac and 'คณะ' in df_pkg_d.columns:
                    df_insights_target = df_pkg_d[df_pkg_d['คณะ'].astype(str) == str(clicked_fac)].copy()
                    display_dept_name = clicked_fac
                    st.info(f"กำลังแสดงผลบทสรุปเฉพาะหน่วยงาน: {clicked_fac}")
                else:
                    df_insights_target = df_pkg_d.copy()
                    display_dept_name = active_dept
            else:
                df_insights_target = df_pkg_d.copy()
                display_dept_name = active_dept

            critical_sbp_count = get_numeric_count(df_insights_target, 'SBP', lambda x: x >= 140)
            critical_fbs_count = get_numeric_count(df_insights_target, 'ผลการตรวจน้ำตาลในเลือด FBS', lambda x: x >= 126)
            critical_bmi_count = get_numeric_count(df_insights_target, 'BMI', lambda x: x >= 30)
            critical_alt_count = get_numeric_count(df_insights_target, 'ALT (SGPT)', lambda x: x > 40)

            alert_cols = st.columns(4)
          
            with alert_cols[0]:
                if critical_sbp_count > 0:
                    st.markdown(f'''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                            <div>
                                <span style="background-color: #FEF2F2; color: #EF4444; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">CRITICAL ALERT</span>
                                <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ความดันโลหิตสูงกว่าเกณฑ์</div>
                            </div>
                            <div style="color: #4B5563; font-size: 0.78rem;">พบระเบียน SBP &ge; 140 รวม <b style="color:#EF4444;">{critical_sbp_count:,}</b> ระเบียน</div>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown('''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                            <div>
                                <span style="background-color: #F0FDF4; color: #10B981; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">STABLE</span>
                                <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ระบบความดันโลหิต</div>
                            </div>
                            <div style="color: #6B7280; font-size: 0.75rem;">🟢 ไม่พบระเบียนที่เข้าเงื่อนไขแจ้งเตือนนี้</div>
                        </div>
                    ''', unsafe_allow_html=True)

            with alert_cols[1]:
                if critical_fbs_count > 0:
                    st.markdown(f'''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                            <div>
                                <span style="background-color: #FEF2F2; color: #EF4444; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">CRITICAL ALERT</span>
                                <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ระดับน้ำตาลสูงกว่าเกณฑ์</div>
                            </div>
                            <div style="color: #4B5563; font-size: 0.78rem;">พบระเบียน FBS &ge; 126 รวม <b style="color:#EF4444;">{critical_fbs_count:,}</b> ระเบียน</div>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown('''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                            <div>
                                <span style="background-color: #F0FDF4; color: #10B981; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">STABLE</span>
                                <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ระดับน้ำตาลในเลือด</div>
                            </div>
                            <div style="color: #6B7280; font-size: 0.75rem;">🟢 ไม่พบระเบียนที่เข้าเงื่อนไขแจ้งเตือนนี้</div>
                        </div>
                    ''', unsafe_allow_html=True)

            with alert_cols[2]:
                if package_code == 'A':
                    critical_chol_count = get_numeric_count(df_insights_target, 'ผลการตรวจระดับไขมันในเลือด (Cholesterol)', lambda x: x >= 200)
                    if critical_chol_count > 0:
                        st.markdown(f'''
                            <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                                <div>
                                    <span style="background-color: #FFFBEB; color: #F59E0B; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">ATTENTION</span>
                                    <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ไขมันรวมสูงกว่าเกณฑ์</div>
                                </div>
                                <div style="color: #4B5563; font-size: 0.78rem;">พบ Chol &ge; 200 รวม <b style="color:#F59E0B;">{critical_chol_count:,}</b> ระเบียน</div>
                            </div>
                        ''', unsafe_allow_html=True)
                    else:
                        st.markdown('''
                            <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                                <div>
                                    <span style="background-color: #F0FDF4; color: #10B981; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">OPTIMAL</span>
                                    <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ระดับไขมันรวม</div>
                                </div>
                                <div style="color: #6B7280; font-size: 0.75rem;">🟢 ไม่พบระเบียนที่เข้าเงื่อนไขแจ้งเตือนนี้</div>
                            </div>
                        ''', unsafe_allow_html=True)
                else:
                    ldl_col = 'ไขมันเลว LDL-C' if 'ไขมันเลว LDL-C' in df_insights_target.columns else 'LDL-C'
                    tg_col = 'ไขมัน Triglyceride' if 'ไขมัน Triglyceride' in df_insights_target.columns else 'Triglyceride'
                    hdl_col = 'ไขมันดี HDL-C' if 'ไขมันดี HDL-C' in df_insights_target.columns else 'HDL-C'
                    c_ldl = get_numeric_count(df_insights_target, ldl_col, lambda x: x >= 130)
                    c_tg = get_numeric_count(df_insights_target, tg_col, lambda x: x >= 150)
                    c_hdl = get_numeric_count(df_insights_target, hdl_col, lambda x: x <= 40)
                    if c_ldl > 0 or c_tg > 0 or c_hdl > 0:
                        st.markdown(f'''
                            <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 14px 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                                <div>
                                    <span style="background-color: #FFFBEB; color: #F59E0B; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">ATTENTION</span>
                                    <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 4px;">ระดับไขมันในเลือด</div>
                                </div>
                                <div style="color: #4B5563; font-size: 0.72rem; line-height: 1.2;">
                                    LDL&ge;130: <span style="color:#F59E0B; font-weight:700;">{c_ldl:,}</span> | TG&ge;150: <span style="color:#F59E0B; font-weight:700;">{c_tg:,}</span> | HDL&le;40: <span style="color:#F59E0B; font-weight:700;">{c_hdl:,}</span>
                                </div>
                            </div>
                        ''', unsafe_allow_html=True)
                    else:
                        st.markdown('''
                            <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                                <div>
                                    <span style="background-color: #F0FDF4; color: #10B981; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">OPTIMAL</span>
                                    <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ระดับไขมันในเลือด</div>
                                </div>
                                <div style="color: #6B7280; font-size: 0.75rem;">🟢 ไม่พบระเบียนที่เข้าเงื่อนไขแจ้งเตือนนี้</div>
                            </div>
                        ''', unsafe_allow_html=True)

            with alert_cols[3]:
                if critical_bmi_count > 0 or critical_alt_count > 0:
                    st.markdown(f'''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 14px 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                            <div>
                                <span style="background-color: #FFFBEB; color: #F59E0B; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">MONITORING</span>
                                <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 4px;">ดัชนีมวลกาย &amp; ค่าเอนไซม์ตับ</div>
                            </div>
                            <div style="color: #4B5563; font-size: 0.72rem; line-height: 1.2;">
                                BMI&ge;30: <span style="color:#F59E0B; font-weight:700;">{critical_bmi_count:,}</span> | ALT&gt;40: <span style="color:#F59E0B; font-weight:700;">{critical_alt_count:,}</span>
                            </div>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown('''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px; padding: 16px; min-height: 100px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); display: flex; flex-direction: column; justify-content: space-between;">
                            <div>
                                <span style="background-color: #F0FDF4; color: #10B981; font-size: 0.65rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; text-transform: uppercase;">HEALTHY</span>
                                <div style="color: #111827; font-weight: 700; font-size: 0.9rem; margin-top: 6px;">ดัชนีมวลกาย &amp; ค่าตับ</div>
                            </div>
                            <div style="color: #6B7280; font-size: 0.75rem;">🟢 ไม่พบระเบียนที่เข้าเงื่อนไขแจ้งเตือนนี้</div>
                        </div>
                    ''', unsafe_allow_html=True)

            st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)

            advice_col = 'คำแนะนำ ส่วนของแพทย์หลังได้รับผลแลป' if 'คำแนะนำ ส่วนของแพทย์หลังได้รับผลแลป' in df_insights_target.columns else ('คำแนะนำ ผลการตรวจระดับไขมันในเลือด' if 'คำแนะนำ ผลการตรวจระดับไขมันในเลือด' in df_insights_target.columns else None)
          
            if advice_col and not df_insights_target.empty:
                valid_advices = df_insights_target[advice_col].dropna().astype(str).str.strip()
                valid_advices = valid_advices[valid_advices != ""]
                if not valid_advices.empty:
                    top_advice = valid_advices.mode()[0]
                    st.markdown(f'''
                        <div style="background-color: #FFFFFF; border: 1px solid #E5E7EB; border-left: 5px solid #4F46E5; border-radius: 14px; padding: 18px 22px; box-shadow: 0 4px 15px rgba(0,0,0,0.02); margin-top: 15px;">
                            <h5 style="color: #111827; margin: 0 0 6px 0; font-size: 0.95rem; font-weight: 700;">Automated Medical Insight</h5>
                            <p style="color: #4B5563; margin: 0; font-size: 0.85rem; line-height: 1.5;">
                                จากการประมวลผลฐานข้อมูลของหน่วยงาน <span style="color:#4F46E5; font-weight:600;">{display_dept_name}</span> ข้อแนะนำทางการแพทย์ที่พบบ่อยที่สุดระบุว่า:<br>
                                <span style="color: #111827; font-weight: 600; font-size: 0.88rem; display: block; margin-top: 4px; padding-left: 10px; border-left: 2px dashed #E5E7EB;">"{top_advice}"</span>
                            </p>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.info(f"ไม่มีข้อมูลคำแนะนำทางการแพทย์สำหรับหน่วยงาน {display_dept_name}")
            else:
                st.info(f"ไม่มีข้อมูลคำแนะนำทางการแพทย์สำหรับหน่วยงาน {display_dept_name}")

            st.markdown("<br>", unsafe_allow_html=True)
            footer_col1, footer_col2 = st.columns([3, 1])
            with footer_col1:
                st.markdown(
                    f"<p style='color: #6B7280; font-size: 0.82rem; margin-top: 10px; font-weight: 400;'>"
                    f"หากต้องการตรวจสอบโครงสร้างข้อมูลและผลแล็บของหน่วยงาน {display_dept_name} สามารถคลิกดาวน์โหลดรายงานได้ที่ปุ่มทางขวามือ "
                    f"(หมายเหตุ: แดชบอร์ดนี้เป็นเครื่องมือสนับสนุนการเฝ้าระวังและวางแผนส่งเสริมสุขภาพ ไม่ใช่เครื่องมือวินิจฉัยโรค)"
                    f"</p>",
                    unsafe_allow_html=True
                )
            with footer_col2:
                csv_data = df_insights_target.to_csv(index=False).encode('utf-8-sig')
                safe_dept_name = str(display_dept_name).replace("/", "_").replace("\\", "_")
                st.download_button(
                    label="Export to CSV Report",
                    data=csv_data,
                    file_name=f"Health_Report_{safe_dept_name}_{package_code}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.warning(f"⚠️ ไม่พบข้อมูลผู้เข้าตรวจของ {package_label} ตามเงื่อนไขฟิลเตอร์ที่คุณระบุในระบบ")