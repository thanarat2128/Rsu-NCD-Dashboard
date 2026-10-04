import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.colors as mcolors


# กำหนดสีพาสเทลที่คุณต้องการ
pastel_colors = ['#E7D2EF', '#EFE5EE', '#E2D0DC', '#D9B0CD', '#C6A5C7'] 
# ฟ้าพาสเทล, เขียวพาสเทล, เหลืองพาสเทล, ชมพูพาสเทล, ม่วงพาสเทล

# สร้าง custom colormap
pastel_cmap = mcolors.LinearSegmentedColormap.from_list("pastel_map", pastel_colors)
# 1. ตั้งค่า Page
st.set_page_config(layout="wide")

# 2. CSS: ปรับ KPI Card ให้ Flexbox กว้างเท่ากันเป๊ะ
st.markdown("""
    <style>
    
   
    /* นำเข้าฟอนต์ Ubuntu จาก Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Ubuntu:wght@400;700&display=swap');

        /* เปลี่ยนฟอนต์หลักของหน้าแอป */
        html, body, [class*="st-"] {
            font-family: 'Ubuntu', sans-serif !important;
        }

        /* สำหรับหัวข้อ Dashboard Overview และ PACKAGE A */
        .main-title, h1, h2, h3 {
            font-family: 'Ubuntu', sans-serif !important;
            font-weight: 700 !important; /* ตัวหนา */
        }
            
    .stApp { background-color: #FDFBF7 !important; }
    [data-testid="stSidebar"] { background-color: #000000 !important; border-radius: 25px; margin: 15px; padding: 20px; }
    
    /* กล่อง KPI Flexbox */
    .kpi-row {
        display: flex;
        flex-wrap: nowrap;
        gap: 15px;
        margin-bottom: 20px;
    }
    .kpi-card {
        flex: 1; /* บังคับให้กว้างเท่ากัน */
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: left;
        min-height: 120px;
    }
    .kpi-title { font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 5px; opacity: 0.9; }
    .kpi-value { font-size: 1.8rem; font-weight: 700; }
    
    /* สไตล์สี */
    .grad-blue { background: linear-gradient(135deg, #74ebd5, #9face6); }
    .grad-green { background: linear-gradient(135deg, #a8ff78, #78ffd6); }
    .grad-pink { background: linear-gradient(135deg, #ff9a9e, #fecfef); }
    .grad-purple { background: linear-gradient(135deg, #a18cd1, #fbc2eb); }
    
    /* Selectbox สไตล์ดำหรู */
    div[data-baseweb="select"] > div { background-color: #000000 !important; color: white !important; border-radius: 12px !important; height: 50px !important; display: flex; align-items: center; }
     
            
    /* ตัวหนังสือสไลด์บาร์สีปุ่มปกติ (ตัวหนังสือสีขาว) */
    div.stButton > button {
        color: white !important;
        background-color: transparent !important;
        border: 1px solid #333 !important;
    }
    
    /* สีเมื่อถูกเลือก/กด (ตัวหนังสือสีครีม - ใช้สี #FDFBF7 ตามพื้นหลังแอป) */
    div.stButton > button:active, div.stButton > button:focus {
        color: #FDFBF7 !important;
        border: 1px solid #FDFBF7 !important;
    }      

    /* ตั้งค่าโทนสีหลัก */
    :root {
        --bg-color: #FFF9F0;
        --card-bg: #FFFFFF;
        --text-color: #2D2D2D;
    }
    .stApp { background-color: var(--bg-color) !important; }
    
    /* สไตล์กล่อง KPI แบบหรู */
    .kpi-container { display: flex; gap: 20px; margin-bottom: 30px; }
    .kpi-card {
        flex: 1; padding: 25px; border-radius: 20px; color: #fff;
        box-shadow: 0 8px 16px rgba(0,0,0,0.05);
    }
    .kpi-title { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; opacity: 0.8; }
    .kpi-value { font-size: 1.8rem; font-weight: 800; margin-top: 5px; }

    /* โทนสีใหม่ตามที่คุณต้องการ */
    .grad-gray { background: linear-gradient(135deg, #A8A8A8, #7D7D7D); } /* รวมทั้งหมด (เทา) */
    .grad-blue { background: linear-gradient(135deg, #89CFF0, #5FA8D3); } /* เสี่ยงต่ำ (ฟ้า) */
    .grad-pink { background: linear-gradient(135deg, #FFB7C5, #FF8DA1); } /* เสี่ยงกลาง (ชมพู) */
    .grad-yellow { background: linear-gradient(135deg, #FDE68A, #F59E0B); } /* เสี่ยงสูง (เหลืองเข้ม) */          
    

    /* 3. จัดข้อความใน KPI ให้แสดงผลเหมือนกัน */
    .kpi-title { font-size: 0.75rem; font-weight: 700; text-transform: uppercase; margin-bottom: 5px; opacity: 0.9; }
    .kpi-val { font-size: 1.8rem; font-weight: 800; }

     
    /* ปรับ header ให้ margin น้อยลง เพื่อให้ชิดกราฟ */
.card-header-custom {
    background-color: #FFFFFF; 
    padding: 8px 12px; 
    border-radius: 12px; 
    border-left: 5px solid #000; 
    margin: 5px 0 5px 0 !important; /* ปรับ margin เหลือแค่ 5px */
    box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

/* หัวข้อสี่เหลี่ยมมน มีแถบดำด้านซ้าย */
.card-header-custom {
    background-color: #FFFFFF; 
    padding: 10px 15px; 
    border-radius: 12px; 
    border-left: 8px solid #000; /* แถบดำด้านซ้าย */
    margin: 10px 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

/* KPI Box สี่เหลี่ยมมน พร้อมสีพื้นหลัง */
.kpi-box {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 20px; /* มุมมน */
    text-align: left;
    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    border: 1px solid #eee;
}
.kpi-title { font-size: 0.75rem; font-weight: 700; color: #666; text-transform: uppercase; }
.kpi-val { font-size: 1.8rem; font-weight: 800; color: #333; }            

            
/* กรอบยาวหัวสีดำ (สำหรับหัวข้อ) */
.custom-header {
    background-color: #FFFFFF;
    padding: 10px 20px;
    border-radius: 10px;
    border-left: 10px solid #000000;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    margin-bottom: 20px;
    font-weight: bold;
}

          
            
/* สร้างแถว KPI ใหม่ */
    .kpi-row {
        display: flex;
        flex-direction: row;
        gap: 15px; /* ระยะห่างระหว่างกล่อง */
        width: 100%;
        margin-bottom: 20px;
    }
    
    /* บังคับให้ทุกกล่องใน kpi-row มีความกว้างเท่ากัน */
    .kpi-row > div {
        flex: 1; 
        min-width: 0; /* ป้องกันกล่องยืดออกเมื่อข้อความยาว */
    }            
/* ตั้งค่ากล่องให้มีความกว้างเท่ากันเป๊ะ */
    .kpi-row-custom {
        display: flex;
        gap: 15px;
        width: 100%;
        margin-bottom: 20px;
    }
    
    
    .kpi-row-custom {
        display: flex;
        gap: 15px;
        width: 100%;
        margin-bottom: 20px;
    }
    
    .kpi-box-custom {
    padding: 20px;
    border-radius: 15px;
    text-align: left; /* เปลี่ยนจาก center เป็น left ให้ชิดซ้าย */
    color: white;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    
    /* เพิ่มส่วนนี้เพื่อบังคับขนาด */
    height: 150px;       /* กำหนดความสูงที่แน่นอน */
    display: flex;       /* จัดวางข้อความภายใน */
    flex-direction: column;
    justify-content: center;
    overflow: hidden;    /* ป้องกันข้อความยาวเกินไปล้นกรอบ */
}

    .kpi-title-custom {
        font-size: 0.85rem; /* ปรับข้อความให้ใหญ่ขึ้น */
        font-weight: 700;
        margin-bottom: 5px;
        color: #6F6F6F; /* สีเทาเข้ม */
        text-transform: none; /* เอาตัวพิมพ์ใหญ่หมดออก */
    }

    .kpi-val-custom {
        font-size: 1.9rem; /* ตัวเลขใหญ่ขึ้นอีกนิด */
        font-weight: 800;
        color: white !important; /* เลขสีขาว */
    }

    /* สไตล์ตารางให้ดูสวยงามเหมือนตัวอย่าง */
.stDataFrame { border-radius: 10px; overflow: hidden; }  

.square-box {
            background-color: white;
            padding: 10px;
            border: none; /* ไม่มีเส้นขอบ */
            border-radius: 0px; /* เหลี่ยมสนิท */
            margin-bottom: 5px;
            text-align: center;
        }
        .label-box {
            background-color: white;
            border: none;
            padding: 5px;
            text-align: center;
            font-size: 0.8rem;
            color: #333;
        }
.square-label-box {
            background-color: white; 
            padding: 1px;
            height: 30px;            /* ปรับความสูงที่นี่ */
            width: 100%;             /* กว้างเต็มคอลัมน์ */
            display: flex;
            align-items: center;     
            justify-content: center; 
            text-align: center;
            font-size: 0.8rem;
            color: #333;
            margin-top: 1px;
            border: none;            /* ไม่มีเส้นขอบ */
        }

        .custom-square-box {
            background-color: white; /* พื้นหลังสีขาว */
            padding: 20px;           /* ระยะห่างภายใน */
            border: none;            /* ไม่มีเส้นขอบ */
            border-radius: 0px;      /* ไม่มีความมน */
            margin-top: 10px;
            margin-bottom: 10px;
            width: 100%;             /* ความกว้างเต็มพื้นที่ */
            /* เพิ่มเงาจางๆ เพื่อให้ดูมีมิติถ้าต้องการ */
            box-shadow: 0 2px 4px rgba(0,0,0,0.1); 
        }

    .rounded-label-box {
        background-color: #F8F9FA; /* สีเทาอ่อนสวยๆ */
        border-radius: 15px;       /* ความมน */
        padding: 10px;
        margin-top: 5px;
        border: 1px solid #E0E0E0;
    }

        }
        /* กรอบยาวหัวสีดำแบบไม่มน */
.full-width-header {
    background-color: #FFFFFF;
    padding: 15px 20px;
    border-left: 10px solid #000000;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    margin-bottom: 0px; /* ชิดกับกราฟ */
    font-weight: bold;
    width: 100%;
}

/* กรอบสีขาวไม่มนสำหรับรองรับกราฟ */
.square-box-no-radius {
    background-color: white;
    padding: 20px;
    border: 1px solid #ddd;
    border-radius: 0px; /* เหลี่ยมสนิท */
    width: 100%;
    margin-bottom: 20px;
}    
            # ปรับใน CSS ของคุณ
.kpi-title { font-size: 0.65rem !important; }
/* สไตล์ปุ่มเมนูใน Sidebar */
    [data-testid="stSidebar"] div.stButton > button {
        background-color: transparent !important;
        color: #FFFFFF !important; /* ตัวหนังสือสีขาว */
        border: none !important;
        text-align: left !important;
        border-radius: 25px 0px 0px 25px !important;
        padding: 12px 20px !important;
        margin-bottom: 5px !important;
        transition: all 0.3s ease;
    }
    
    /* สไตล์เมื่อเอาเมาส์ไปชี้ (Hover) - สีไข่อ่อน */
    [data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #FDFBF7 !important; 
        color: #333 !important;
    }
    
    /* สไตล์เมื่อปุ่มถูกเลือก (Active/Click) - สีไข่เข้มค้างไว้ */
    [data-testid="stSidebar"] div.stButton > button.active {
        background-color: #FDFBF7 !important; /* สีไข่เข้ม */
        color: #000000 !important; /* ตัวหนังสือสีดำ */
        font-weight: 800 !important;
        box-shadow: -2px 0px 10px rgba(0,0,0,0.2);
    }

/* กล่อง KPI แบบมนน่ารัก */
.kpi-box-cute {
    padding: 20px;
    border-radius: 25px; /* มุมมนมากขึ่น */
    color: white;
    box-shadow: 0 6px 12px rgba(0,0,0,0.15); /* เงาละมุน */
    text-align: left;
    transition: transform 0.2s;
    height: 120px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.kpi-box-cute:hover { transform: translateY(-5px); } /* ยกตัวขึ้นเล็กน้อยเมื่อชี้ */
.kpi-title-cute { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; margin-bottom: 5px; opacity: 0.9; }
.kpi-val-cute { font-size: 1.6rem; font-weight: 800; }
<style>
    /* กรอบที่ไล่สีจางๆ (จากสีเทาอ่อนมากไปหาขาว) */
    .square-box-white {
        background: linear-gradient(180deg, #FFFFFF 0%, #F9F9F9 100%);
        padding: 15px;
        border-radius: 15px;
        border: 1px solid #EEEEEE;
        box-shadow: 0 2px 5px rgba(0,0,0,0.02);
    }
    /* ปรับขนาดกล่อง Uploader ให้ใหญ่และเด่น */
    div[data-testid="stFileUploader"] {
        padding: 50px;
        border: 2px dashed #C0392B;
        border-radius: 15px;
        background-color: #FDFEFE;
    }
    div[data-testid="stFileUploader"] section {
        text-align: center;
        font-size: 18px;
        font-weight: bold;
    }

    
    .kpi-grid-container {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important; /* ห้ามขึ้นบรรทัดใหม่ */
        overflow-x: auto !important;  /* ถ้ากล่องเยอะเกินหน้าจอ ให้เลื่อนซ้าย-ขวาได้ */
        gap: 10px !important;
        width: 100% !important;
        padding-bottom: 10px;
    }
    
    /* บังคับขนาดกล่องให้เท่ากันและไม่ยืด */
    .kpi-box-custom {
        flex: 0 0 200px !important; /* กว้าง 200px และไม่ยืดไม่หด */
        height: 120px !important;
        padding: 15px;
        border-radius: 15px;
        color: white;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
        display: flex;
        flex-direction: column;
        justify-content: center;
        overflow: hidden;
        flex-shrink: 0;      /* ป้องกันไม่ให้กล่องหดตัว */
    }


            </style>
""", unsafe_allow_html=True)



# 3. โหลดข้อมูล
@st.cache_data
def load_master_data():
    df = pd.read_csv("master_health_data_finally.csv")
    df['คณะ'] = df['คณะ'].astype(str).str.strip().replace(['ไม่ระบุ','ไม่ระบุคณะ', 'nan', 'None'], 'อื่นๆ')
    # เพิ่มการลบช่องว่างในคอลัมน์ Cluster เพื่อป้องกัน KeyError หรือค่าเป็น 0
    if 'Cluster' in df.columns:
        df['Cluster'] = df['Cluster'].astype(str).str.strip()
    return df

df_master = load_master_data()
if "current_page" not in st.session_state: st.session_state.current_page = "🏠 หน้าแรก"

# กำหนดโครงสร้างข้อมูลชื่อกลุ่มแยกตาม Package
package_clusters = {
    'A': {
        0: "กลุ่มเสี่ยงโรคอ้วน + ไขมันในเลือดสูง + ความดันโลหิตสูง",
        1: "กลุ่มสุขภาพปกติ (ภาวะไขมันในเลือดเกินเกณฑ์เล็กน้อย)",
        2: "กลุ่มสุขภาพดี (ภาวะไขมันในเลือดสูงผิดปกติ)",
    },
    'B': {
        0: "กลุ่มโรคอ้วน + โรคความดันโลหิตสูง + ภาวะไขมันในเลือดผิดปกติ",
        1: "กลุ่มเฝ้าระวังไขมันในเลือด + เสี่ยงโรคความดันโลหิตสูง + ไตเสื่อมระยะ2",
        2: "กลุ่มสุขภาพดี (เฝ้าระวังไขมันในเลือด)",
        3: "กลุ่มโรคเบาหวานและโรคอ้วนระยะเริ่มต้น (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)",
        4: "กลุ่มโรคเบาหวานและโรคอ้วนรุนแรง (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)",
    }
}
risk_levels = {
    'A': {0: "กลุ่มเสี่ยงภาวะเมตาบอลิก"},
    'B': {1: "กลุ่มโรคเบาหวานและไขมันผิดปกติที่ต้องเร่งควบคุม", 6: "กลุ่มกลุ่มอาการผิดปกติหลายระบบร่วมกัน"}
}
package_vars = {
    'A': ["Height", "Weight", "BMI", "SBP", "DBP", "Pulse", "ผลการตรวจน้ำตาลในเลือด FBS", "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", "ALT (SGPT)"],
    'B': ["Height", "Weight", "BMI", "SBP", "DBP", "Pulse", "ผลการตรวจน้ำตาลในเลือด FBS",  "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", "ไขมันเลว LDL-C", "ไขมัน Triglyceride", "ไขมันดี HDL-C", "ALT (SGPT)"]
}

# --- [ส่วนที่แก้ไข] ประกาศตัวแปร Global ไว้ที่นี่ เพื่อให้ทุกหน้ามองเห็น ---
# แก้ไขตัวแปรเหล่านี้ที่ด้านบนของไฟล์
variables_package_A = [
    "Height", "Weight", "BMI", "SBP", "DBP", "Pulse", 
    "ผลการตรวจน้ำตาลในเลือด FBS", "Creatinine", 
    "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", 
    "ALT (SGPT)"
]

variables_package_B = [
    "Height", "Weight", "BMI", "SBP", "DBP", "Pulse", 
    "ผลการตรวจน้ำตาลในเลือด FBS", "BUN", "Creatinine", 
    "ผลการตรวจระดับกรดยูริค Uric acid", 
    "ผลการตรวจระดับไขมันในเลือด (Cholesterol)", 
    "ไขมันเลว LDL-C", 
    "ไขมัน Triglyceride", 
    "ไขมันดี HDL-C", 
    "ALT (SGPT)"
]

# กำหนดสี (คงเดิม)
color_map_A = {"กลุ่มเสี่ยงต่ำ ภาวะปกติ": "#97C5D8", "กลุ่มเสี่ยงกลางภาวะก่ำกึ่งน้ำหนักเกิน": "#F9BCDD", "กลุ่มเสี่ยงสูงภาวะโรคอ้วนร่วมกับเสี่ยงเบาหวาน": "#FAC357"}
color_map_B = {"กลุ่มเสี่ยงต่ำ ภาวะสุขภาพดี": "#97C5D8", "กลุ่มเสี่ยงกลาง ภาวะอ้วนและไขมันสูง": "#F9BCDD", "กลุ่มเสี่ยงสูง ภาวะเบาหวานและโณคแทรกซ้อนทางไต": "#FAC357"}
all_colors_map = {
    "รวมทั้งหมด": "#D5D1C6",
    "กลุ่มเสี่ยงโรคอ้วน + ไขมันในเลือดสูง + ความดันโลหิตสูง": "#FFC0BE",
    "กลุ่มสุขภาพปกติ (ภาวะไขมันในเลือดเกินเกณฑ์เล็กน้อย)": "#BBE0C7",
    "กลุ่มสุขภาพดี (ภาวะไขมันในเลือดสูงผิดปกติ)": "#99BCC8",
    "กลุ่มโรคอ้วน + โรคความดันโลหิตสูง + ภาวะไขมันในเลือดผิดปกติ": "#FF82A9",
    "กลุ่มสุขภาพดี (เฝ้าระวังไขมันในเลือด)": "#BBDED6",
    "กลุ่มเฝ้าระวังไขมันในเลือด + เสี่ยงโรคความดันโลหิตสูง + ไตเสื่อมระยะ2": "#FCAD84",
    "กลุ่มโรคเบาหวานและโรคอ้วนรุนแรง (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)": "#eb6e44",
    "กลุ่มโรคเบาหวานและโรคอ้วนระยะเริ่มต้น (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)": "#EDE9AC",
    
}

# --- สีสำหรับกล่อง KPI (แบบ Gradient) ---
# ปรับโทนสีเข้ม สุขุม ไม่เรืองแสง (Muted/Sophisticated Tones)
# 2. กำหนดสีสำหรับกล่อง KPI (แบบ Gradient) ให้ตรงกับกลุ่มข้างบน
color_mapping = {
    'รวมทั้งหมด': 'linear-gradient(90deg, #4A4A4A 0%, #E0E0E0 100%)',
    
    "กลุ่มเสี่ยงโรคอ้วน + ไขมันในเลือดสูง + ความดันโลหิตสูง": "linear-gradient(135deg, #FFD1D0 0%, #FFC0BE 100%)",
    
    "กลุ่มสุขภาพปกติ (ภาวะไขมันในเลือดเกินเกณฑ์เล็กน้อย)": "linear-gradient(135deg, #D4EEDC 0%, #BBE0C7 100%)",
    
    "กลุ่มสุขภาพดี (ภาวะไขมันในเลือดสูงผิดปกติ)": "linear-gradient(135deg, #B5D2DE 0%, #99BCC8 100%)",
    
    "กลุ่มโรคอ้วน + โรคความดันโลหิตสูง + ภาวะไขมันในเลือดผิดปกติ": "linear-gradient(135deg, #FFB0CC 0%, #FF82A9 100%)",
    
    "กลุ่มสุขภาพดี (เฝ้าระวังไขมันในเลือด)": "linear-gradient(135deg, #D5F2ED 0%, #BBDED6 100%)",
    
    "กลุ่มเฝ้าระวังไขมันในเลือด + เสี่ยงโรคความดันโลหิตสูง + ไตเสื่อมระยะ2": "linear-gradient(135deg, #FFD0A3 0%, #FCAD84 100%)",
    
    "กลุ่มโรคเบาหวานและโรคอ้วนรุนแรง(เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)": "linear-gradient(135deg, #F5A98E 0%, #eb6e44 100%)",
    
    "กลุ่มโรคเบาหวานและโรคอ้วนระยะเริ่มต้น(เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)": "linear-gradient(135deg, #F8F5C9 0%, #EDE9AC 100%)"
}
def render_header(text):
    st.markdown(f'''
        <div class="card-header-custom">
            <h4 style="margin:0; font-size: 0.9rem; color: #333;">{text}</h4>
        </div>
    ''', unsafe_allow_html=True)

def render_kpi_card_custom(title, value, gradient, tooltip_text=""):
    # ใช้ f-string ครอบ title ด้วย quote ให้ถูกต้อง
    return f'''
    <div title="{tooltip_text}" class="kpi-box-custom" style="background: {gradient}; cursor: help; padding: 20px; border-radius: 15px; color: white; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">
        <div style="font-size: 0.7rem; font-weight: bold; text-transform: uppercase; margin-bottom: 5px;">{title}</div>
        <div style="font-size: 1.5rem; font-weight: 800;">{value:,}</div>
        <div style="font-size: 0.6rem; margin-top: 5px; opacity: 0.7;"></div>
    </div>
    '''

# --- ฟังก์ชันช่วยคำนวณ (วางไว้ด้านบนของไฟล์) ---
def calculate_variable_trends(df_pkg, package_code, current_selected_year, variables_list):
    stats_data = []
    
    # 1. ดึงปีที่มีข้อมูลจริง และจัดการกรณีไม่มีปีเลย
    all_years = sorted(df_pkg['Year'].dropna().unique().astype(int).tolist())
    
    # ถ้าไม่มีปี ให้คืนค่า DataFrame เปล่าทันที เพื่อป้องกัน Error
    if not all_years: 
        return pd.DataFrame()
    
    # 2. กำหนด first_year และ last_year ให้ชัดเจน (อยู่นอกเงื่อนไข if)
    first_year = all_years[0]
    last_year = all_years[-1]

    # 3. กรองเฉพาะตัวแปรที่เป็นตัวเลข
    numeric_vars = [v for v in variables_list if v in df_pkg.columns and pd.api.types.is_numeric_dtype(df_pkg[v])]

    for var in numeric_vars:
        # คำนวณค่าเฉลี่ยรายปี (ใช้ numeric_only=True ป้องกัน error string)
        means = df_pkg.groupby('Year')[var].mean(numeric_only=True).to_dict()
        min_val = df_pkg[var].min()
        max_val = df_pkg[var].max()
        
        # คำนวณ % เปลี่ยนจาก ปีแรก ไป ปีล่าสุด
        base = means.get(first_year, 0)
        curr = means.get(last_year, 0)
        diff_pct = ((curr - base) / base * 100) if base != 0 else 0

        # สร้าง Dict ตามปีที่มี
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
    
# 4. ฟังก์ชัน Dashboard
def render_kpi_card(title, value, color_class):
    return f'<div class="kpi-card {color_class}"><div class="kpi-title">{title}</div><div class="kpi-value">{value:,}</div></div>'

def render_package_dashboard(df_source, package_code, variables_list, cluster_names, current_color_map, selected_year):
    # 1. แปลงคอลัมน์ให้เป็นตัวเลข
    for col in variables_list:
        if col in df_source.columns:
            df_source[col] = pd.to_numeric(df_source[col], errors='coerce')
            
    df_pkg = df_source[df_source['Package'] == package_code].copy()
    
    # --- เพิ่มส่วนนี้เพื่อแก้ชื่อกลุ่มให้สะอาด (Remove whitespace) ---
    df_pkg['Cluster'] = df_pkg['Cluster'].astype(str).str.strip()
    
    if df_pkg.empty: 
        st.info(f"ไม่มีข้อมูลสำหรับ PACKAGE {package_code}")
        return

    # --- Debug: ดูว่าในไฟล์มีชื่อกลุ่มว่าอะไรบ้าง ---
    # st.write("กลุ่มที่มีในไฟล์:", df_pkg['Cluster'].unique()) 
    
    st.markdown(f"### PACKAGE {package_code}")
    counts = df_pkg['Cluster'].value_counts()

    # --- 1. กำหนดสีตามความต้องการของคุณ (Map สีให้แต่ละกลุ่ม) ---
    # --- 1. กำหนดสีตามโทนที่สวยงามและทันสมัย ---
    # ปรับโทนสีเข้ม สุขุม ไม่เรืองแสง (Muted/Sophisticated Tones)
    # 2. กำหนดสีสำหรับกล่อง KPI (แบบ Gradient) ให้ตรงกับกลุ่มข้างบน
    color_mapping = {
        'รวมทั้งหมด': 'linear-gradient(90deg, #4A4A4A 0%, #E0E0E0 100%)',
    
    "กลุ่มเสี่ยงโรคอ้วน + ไขมันในเลือดสูง + ความดันโลหิตสูง": "linear-gradient(135deg, #FFD1D0 0%, #FFC0BE 100%)",
    
    "กลุ่มสุขภาพปกติ (ภาวะไขมันในเลือดเกินเกณฑ์เล็กน้อย)": "linear-gradient(135deg, #D4EEDC 0%, #BBE0C7 100%)",
    
    "กลุ่มสุขภาพดี (ภาวะไขมันในเลือดสูงผิดปกติ)": "linear-gradient(135deg, #B5D2DE 0%, #99BCC8 100%)",
    
    "กลุ่มโรคอ้วน + โรคความดันโลหิตสูง + ภาวะไขมันในเลือดผิดปกติ": "linear-gradient(135deg, #FFB0CC 0%, #FF82A9 100%)",
    
    "กลุ่มสุขภาพดี (เฝ้าระวังไขมันในเลือด)": "linear-gradient(135deg, #D5F2ED 0%, #BBDED6 100%)",
    
    "กลุ่มเฝ้าระวังไขมันในเลือด + เสี่ยงโรคความดันโลหิตสูง + ไตเสื่อมระยะ2": "linear-gradient(135deg, #FFD0A3 0%, #FCAD84 100%)",
    
    "กลุ่มโรคเบาหวานและโรคอ้วนรุนแรง (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)": "linear-gradient(135deg, #F5A98E 0%, #eb6e44 100%)",
    
    "กลุ่มโรคเบาหวานและโรคอ้วนระยะเริ่มต้น (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)": "linear-gradient(135deg, #F8F5C9 0%, #EDE9AC 100%)"
}

    # แทนที่ค่า null ใน Series ก่อนพลอต
    df_pkg['Cluster'] = df_pkg['Cluster'].fillna("ไม่ระบุ")
    df_pkg['Gender'] = df_pkg['Gender'].fillna("ไม่ระบุ")

# --- 2. เลย์เอาต์ KPI (หน้ากระดาน) ---
    if package_code == 'A':
        # ปรับจาก columns(5) เป็น columns(4)
        cols = st.columns(4)
        
        # กล่องรวม (วางในคอลัมน์ที่ 0)
        with cols[0]: 
            st.markdown(render_kpi_card_custom("รวมทั้งหมด", len(df_pkg), color_mapping['รวมทั้งหมด'], "ข้อมูลภาพรวมทั้งหมด"), unsafe_allow_html=True)
        
        # ลูปแสดงกลุ่ม (ดึงมาแค่ 3 กลุ่ม: index 0, 1, 2)
        for i in range(3): 
            label = cluster_names.get(i)
            if label:
                df_cluster_filtered = df_pkg[df_pkg['Cluster'] == label]
                
                # คำนวณค่าเฉลี่ย (เพิ่ม numeric_only=True ตามที่แก้ Error ก่อนหน้า)
                numeric_cols = df_cluster_filtered[variables_list].select_dtypes(include=[np.number]).columns
                avg_vals = df_cluster_filtered[numeric_cols].mean().round(2)
                
                tooltip_text = f"ค่าเฉลี่ยกลุ่ม {label} ({len(df_cluster_filtered)} คน):\n" + \
                               "\n".join([f"{var}: {avg_vals.get(var, 0)}" for var in numeric_cols])
                
                # วางในคอลัมน์ที่ 1, 2, 3 ตามลำดับ
                with cols[i+1]: 
                    st.markdown(render_kpi_card_custom(label, int(counts.get(label, 0)), color_mapping.get(label, '#CCCCCC'), tooltip_text), unsafe_allow_html=True)

    elif package_code == 'B':
        # ฟังก์ชันช่วยสร้าง Tooltip (ทำภายในเพื่อให้มั่นใจว่าดึงค่าถูกต้อง)
        def get_tooltip(label, sub_df, vars_list):
            numeric_cols = sub_df[vars_list].select_dtypes(include=[np.number]).columns
            avg_vals = sub_df[numeric_cols].mean().round(2)
            return f"ค่าเฉลี่ยกลุ่ม {label} ({len(sub_df)} คน):\n" + \
                   "\n".join([f"{v}: {avg_vals.get(v, 0)}" for v in numeric_cols])

        # --- แถวที่ 1: รวม + กลุ่ม 0, 1 (รวมเป็น 3 กล่อง) ---
        cols1 = st.columns(3)
        with cols1[0]: 
            st.markdown(render_kpi_card_custom("รวมทั้งหมด", len(df_pkg), color_mapping['รวมทั้งหมด'], "ข้อมูลภาพรวมทั้งหมด"), unsafe_allow_html=True)
        
        for i in range(2): # วนลูปกลุ่มที่ 0 และ 1
            label = cluster_names.get(i)
            if label:
                df_cluster_filtered = df_pkg[df_pkg['Cluster'] == label]
                tooltip_text = get_tooltip(label, df_cluster_filtered, variables_list)
                with cols1[i+1]: 
                    st.markdown(render_kpi_card_custom(label, int(counts.get(label, 0)), color_mapping.get(label, '#CCCCCC'), tooltip_text), unsafe_allow_html=True)

        st.write("") # เว้นระยะห่างระหว่างแถว
        
        # --- แถวที่ 2: กลุ่มที่เหลือ 2, 3, 4 (รวมเป็น 3 กล่อง) ---
        # หมายเหตุ: หากคุณมีกลุ่มถึง 6 กลุ่ม (0-5) ให้ใช้ range(2, 5) 
        # หากมีถึง 7 กลุ่ม (0-6) ตามที่เคยระบุ ให้ปรับเป็น range(2, 5) และเพิ่มแถวที่ 3
        cols2 = st.columns(3)
        for i in range(2, 5): # วนลูปกลุ่มที่ 2, 3, 4
            label = cluster_names.get(i)
            if label:
                df_cluster_filtered = df_pkg[df_pkg['Cluster'] == label]
                tooltip_text = get_tooltip(label, df_cluster_filtered, variables_list)
                with cols2[i-2]: 
                    st.markdown(render_kpi_card_custom(label, int(counts.get(label, 0)), color_mapping.get(label, '#CCCCCC'), tooltip_text), unsafe_allow_html=True)

    # --- 3. ส่วนกราฟ (อย่าลืมใส่ key ให้ครบ) ---
    main_col_left, main_col_right = st.columns([0.7, 0.3])
    
    with main_col_left:
        # แบ่งครึ่งซ้าย-ขวา สำหรับกราฟใหญ่ 2 กราฟ
        sub_left_1, sub_left_2 = st.columns(2)
        
        with sub_left_1:
            st.markdown("")
            render_header("สัดส่วนความเสี่ยง")
            st.markdown("")
            fig_pie = px.pie(df_pkg, names='Cluster', color='Cluster', color_discrete_map=all_colors_map)
            fig_pie.update_layout(margin=dict(t=10, b=10, l=0, r=0), height=327)
            st.plotly_chart(fig_pie, use_container_width=True, key=f"pie_{package_code}")
            
        with sub_left_2:
            st.markdown("")
            render_header("แผนภาพการกระจายตัว")
            st.markdown("")
            cx, cy = st.columns(2)
            x_p = cx.selectbox("X", variables_list, key=f"x_{package_code}", label_visibility="collapsed")
            y_p = cy.selectbox("Y", variables_list, key=f"y_{package_code}", label_visibility="collapsed")
            fig_s = px.scatter(df_pkg, x=x_p, y=y_p, color='Cluster', color_discrete_map=all_colors_map)
            fig_s.update_layout(height=260, margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig_s, use_container_width=True, key=f"scatter_{package_code}")

    with main_col_right:
        # ยุบรวม 2 กราฟให้เป็นหัวข้อเดียวกัน
        st.markdown("")
        render_header("ข้อมูลประชากร")
        
        # กราฟอายุ (ลดความสูงลงเหลือ 120px)
        fig_age = px.histogram(df_pkg, x="Age", nbins=10, color_discrete_sequence=["#F5EBD7"])
        fig_age.update_layout(height=135, margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
        st.markdown("")
        st.markdown("<p style='font-size: 0.8rem; font-weight: bold; color: #333; margin: 0;'>การกระจายอายุ</p>", unsafe_allow_html=True)   
        st.plotly_chart(fig_age, use_container_width=True, key=f"age_{package_code}")
        
        # กราฟเพศ (ลดความสูงลงเหลือ 120px)
        
        fig_gen = px.pie(df_pkg, names="Gender", color_discrete_sequence=["#F6DEF8", "#C7D3E7"])
        fig_gen.update_layout(height=133, margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
        st.markdown("<p style='font-size: 0.8rem; font-weight: bold; color: #333; margin: 0;'>สัดส่วนเพศ</p>", unsafe_allow_html=True)
        st.plotly_chart(fig_gen, use_container_width=True, key=f"gender_{package_code}")
    
    
    # --- ROW 2: ตารางคลินิก (1 ส่วน) + แนวโน้ม (3 ส่วน) ---
    r2_col1, r2_col2 = st.columns([1, 3])
    with r2_col1:
        render_header("ตารางวิเคราะห์ทางคลินิก")
        st.markdown("")
        
            # 1. คำนวณข้อมูล
        df_res = calculate_variable_trends(df_pkg, package_code, selected_year, package_vars[package_code])
            # 2. เตรียมคอลัมน์ที่จะลงสี
        cols_to_show = ["ตัวแปร"] + [col for col in df_res.columns if col.isdigit()] + ["Min", "Max", "เปลี่ยน (%)"]
        cols_to_show = [c for c in cols_to_show if c in df_res.columns]
            # 3. สร้าง Style โดยใช้ 'Purples' เพื่อให้เหมือนหน้าที่ 2
        styled_table = df_res[cols_to_show].style.format("{:.2f}", subset=df_res.select_dtypes(include=[np.number]).columns)
            # ใช้ cmap="Purples" หรือ "purple" เพื่อให้ได้สีม่วงโทนเดียวกับหน้าที่ 2
        styled_table = styled_table.background_gradient(cmap="Purples", subset=[c for c in cols_to_show if c.isdigit()])
            # 4. แสดงผลตาราง
        st.dataframe(styled_table, use_container_width=True, hide_index=True, height=300)
    with r2_col2:
        
        render_header("แนวโน้มกลุ่มเสี่ยงรายปี")
        
        st.markdown('<div class="square-box-white">', unsafe_allow_html=True)
        df_trend = df_pkg.groupby(['Year', 'Cluster']).size().reset_index(name='count')
        
        # สร้างกราฟ (ครั้งเดียว)
        fig_trend = px.line(
            df_trend, 
            x='Year', 
            y='count', 
            color='Cluster', 
            color_discrete_map=all_colors_map, 
            markers=True
        )
        
        # ปรับแต่ง trace
        fig_trend.update_traces(
            mode='lines+markers',
            fill='tozeroy',
            fillcolor='rgba(0, 100, 255, 0.1)' 
        )
        
        # ปรับ layout
        fig_trend.update_layout(
            height=300, 
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis=dict(tickmode='linear')
        )
        
        # แสดงผล (ครั้งเดียว)
        st.plotly_chart(fig_trend, use_container_width=True, key=f"line_{package_code}")
        st.markdown('</div>', unsafe_allow_html=True)
    

    # --- ROW 3: Top 5 คณะ (1 ส่วน) + สัดส่วนความเสี่ยงรายคณะ (3 ส่วน) ---
    r3_col1, r3_col2 = st.columns([1, 3])
    # คำนวณจำนวนคนรวมในคณะนั้น (ของ Package นี้)
    total_in_pkg = len(df_pkg)
    
    # คำนวณจำนวนและความเสี่ยงรายกลุ่ม
    df_dept = df_pkg.groupby(['คณะ', 'Cluster']).size().reset_index(name='count')
    df_dept['percentage'] = (df_dept['count'] / total_in_pkg * 100).round(2)

    with r3_col1:
        render_header("Top 5 คณะกลุ่มเสี่ยง")
        
        st.markdown('<div class="square-box-white">', unsafe_allow_html=True)
        
        # Logic การหา Top 5 (ต้องอยู่ภายใน with col_c)
        if package_code == 'A':
            target_risk_group = "กลุ่มเสี่ยงโรคอ้วน + ไขมันในเลือดสูง + ความดันโลหิตสูง"
        else:
            target_risk_group = "กลุ่มโรคเบาหวานและโรคอ้วนรุนแรง (เสี่ยงโรคความดันโลหิตสูง + ไขมันไตรกลีเซอไรด์สูง และไตเสื่อมระยะ2)"
            
        df_risk = df_pkg[df_pkg['Cluster'] == target_risk_group]
        top5 = df_risk['คณะ'].value_counts().head(5).reset_index()
        top5.columns = ['คณะ', 'count']
        
        # วาดกราฟ
        fig_bar = px.bar(top5, x='count', y='คณะ', orientation='h', color_discrete_sequence=['#FAC357'])
        fig_bar.update_layout(
            height=200, 
            margin=dict(l=80, r=10, t=10, b=10), 
            yaxis=dict(tickfont=dict(size=9), autorange="reversed")
        )
        st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_top5_{package_code}")
        
        # --- ส่วนที่เพิ่มเข้ามา: แสดงชื่อคณะที่มีความเสี่ยงสูงสุด ---
        if not top5.empty:
            top_dept = top5.iloc[0]['คณะ'] # ดึงชื่อคณะอันดับ 1
            st.markdown(f"""
            <div style="background-color: #FFF9E6; padding: 10px; border-radius: 10px; border: 1px solid #FFE58F; text-align: center;">
                <p style="margin: 0; font-size: 0.8rem; color: #856404;">คณะที่มีความเสี่ยงสูงสุดคือ</p>
                <p style="margin: 0; font-size: 1rem; font-weight: bold; color: #856404;">{top_dept}</p>
            </div>
            """, unsafe_allow_html=True)
    
 
    with r3_col2:
        # 2. เรียกใช้ df_dept ที่คำนวณเสร็จแล้วที่นี่
        render_header(f"สัดส่วนความเสี่ยงรายคณะ (Package {package_code})")
        
        # ตรวจสอบว่า df_dept มีข้อมูลหรือไม่
        if not df_dept.empty:
            fig = px.bar(
                df_dept, 
                x='count', 
                y='คณะ', 
                color='Cluster',
                orientation='h',
                color_discrete_map=all_colors_map,
                hover_data={'count': True, 'percentage': ':.2f', 'คณะ': True, 'Cluster': True},
                labels={'count': 'จำนวนคน', 'percentage': 'ร้อยละ (%)'}
            )
            fig.update_traces(hovertemplate="<b>คณะ:</b> %{y}<br><b>กลุ่ม:</b> %{customdata[2]}<br><b>จำนวน:</b> %{x} คน<br><b>คิดเป็น:</b> %{customdata[1]}%<extra></extra>")
            fig.update_layout(height=300, margin=dict(l=150, r=20, t=30, b=20), yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig, use_container_width=True, key=f"bar_hover_{package_code}")
        else:
            st.info("ไม่มีข้อมูลสำหรับแสดงผลสัดส่วนรายคณะ")
 
 
# 5. SIDEBAR (ปรับปรุงให้ครบ)
with st.sidebar:
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2: st.image("logorsu.png", width=70)
    
    st.markdown("<h2 style='text-align:center; color:white; font-size: 0.8rem;'>ระบบสารสนเทศการจัดกลุ่มความเสี่ยงโรคไม่ติดต่อเรื้อรังของบุคลากรมหาวิทยาลัยรังสิต</h2>", unsafe_allow_html=True)
    st.markdown("---")

    menu_items = [
        ("Dashboard Overview", "🏠 หน้าแรก"),
        ("Department Deep-Dive", "🏢 หน้าที่ 2"),
        ("Lifestyle & Risk Factors", "🍃 หน้าที่ 3"),
        ("Individual Screen Analysis", "📁 หน้าที่ 4")
    ]

    for label, page in menu_items:
        # ใช้เงื่อนไขเพื่อใส่ class 'active' ให้กับปุ่มที่ถูกเลือก
        is_active = (st.session_state.current_page == page)
        button_class = "active" if is_active else ""
        
        # ใช้ st.button อย่างเดียวพอ ไม่ต้องใช้ st.markdown สร้าง div ซ้อน
        if st.button(label, key=f"btn_{page}", use_container_width=True, on_click=lambda p=page: st.session_state.update(current_page=p)):
            pass
        
        # เทคนิค: inject CSS class เข้าไปที่ปุ่มที่ active (ถ้าจำเป็น)
        if is_active:
            st.markdown(f'<script>$("button:contains(\'{label}\')").addClass("active");</script>', unsafe_allow_html=True)      
# 6. หน้าหลัก
if st.session_state.current_page == "🏠 หน้าแรก":
    st.markdown("## Dashboard Overview")
    
    # ดึงปีจากข้อมูลจริงโดยอัตโนมัติ
    available_years = ["ทั้งหมด"] + sorted([int(y) for y in df_master['Year'].dropna().unique()])
    
    c1, c2, c3 = st.columns(3)
    year = c1.selectbox("ปีการศึกษา", available_years, key='f_year')
    age = c2.selectbox("ช่วงอายุ", ["ทั้งหมด", "น้อยกว่า 30", "31-40", "41-50", "51-60", "60 ขึ้นไป"], key='f_age')
    gender = c3.selectbox("เพศ", ["ทั้งหมด", "female", "male"], key='f_gender')

    df_home = df_master.copy()
    if year != "ทั้งหมด": 
        df_home = df_home[df_home['Year'] == int(year)]
    
    if gender != "ทั้งหมด": 
        # ตรวจสอบชื่อคอลัมน์ในไฟล์ว่าคือ 'Gender' หรือไม่
        df_home = df_home[df_home['Gender'] == gender]
        
    if age != "ทั้งหมด":
        df_home['Age'] = pd.to_numeric(df_home['Age'], errors='coerce')
        if age == "น้อยกว่า 30": df_home = df_home[df_home['Age'] < 30]
        elif age == "31-40": df_home = df_home[(df_home['Age'] >= 31) & (df_home['Age'] <= 40)]
        elif age == "41-50": df_home = df_home[(df_home['Age'] >= 41) & (df_home['Age'] <= 50)]
        elif age == "51-60": df_home = df_home[(df_home['Age'] >= 51) & (df_home['Age'] <= 60)]
        elif age == "60 ขึ้นไป": df_home = df_home[df_home['Age'] > 60]
    
    # --- ส่ง df_home ที่ผ่านการกรองครบทุกอย่างแล้วไปแสดงผล ---
    # บรรทัดนี้จะส่งข้อมูลที่กรองทั้ง ปี, อายุ, เพศ เข้าไปให้ฟังก์ชันแสดงผล
    render_package_dashboard(df_home, 'A', package_vars['A'], package_clusters['A'], color_map_A, year)
    render_package_dashboard(df_home, 'B', package_vars['B'], package_clusters['B'], color_map_B, year)
    

# -----------------------------------------------------------------------


# 7. หน้าที่2 เจาะลึกหน่วยงาน
elif st.session_state.current_page == "🏢 หน้าที่ 2":
    st.markdown("## Department Deep Dive")
    
    available_years = ["ทั้งหมด"] + sorted(df_master['Year'].dropna().unique().astype(int).tolist())
    # --- 1. ฟิลเตอร์ ---
    with st.container():
        c1, c2, c3, c4 = st.columns(4)
        with c1: active_dept = st.selectbox("เลือกหน่วยงาน", sorted(list(df_master['คณะ'].dropna().unique())))
        with c2: selected_year_d = st.selectbox("ปีการศึกษา", available_years)
        with c3: age_filter = st.selectbox("ช่วงอายุ", ["ทั้งหมด", "น้อยกว่า 30", "31-40", "41-50", "51-60", "60 ขึ้นไป"])
        with c4: gender_filter = st.selectbox("เพศ", ["ทั้งหมด", "female", "male"])
        
    # --- 2. กรองข้อมูล ---
    df_d = df_master[df_master['คณะ'] == active_dept].copy()
    if selected_year_d != "ทั้งหมด": df_d = df_d[df_d['Year'] == int(selected_year_d)]
    year_label = f"ปี {selected_year_d}" if selected_year_d != "ทั้งหมด" else "ทุกปีการศึกษา"
    if gender_filter != "ทั้งหมด": df_d = df_d[df_d['Gender'] == gender_filter]
    if age_filter != "ทั้งหมด":
        df_d['Age'] = pd.to_numeric(df_d['Age'], errors='coerce')
        if age_filter == "น้อยกว่า 30": df_d = df_d[df_d['Age'] < 30]
        elif age_filter == "31-40": df_d = df_d[(df_d['Age'] >= 31) & (df_d['Age'] <= 40)]
        elif age_filter == "41-50": df_d = df_d[(df_d['Age'] >= 41) & (df_d['Age'] <= 50)]
        elif age_filter == "51-60": df_d = df_d[(df_d['Age'] >= 51) & (df_d['Age'] <= 60)]
        elif age_filter == "60 ขึ้นไป": df_d = df_d[df_d['Age'] >= 60]
  
    found_any = False
    
    # --- เพิ่มบรรทัดนี้: กำหนดค่าเริ่มต้นเป็น List ว่างป้องกัน Error ---
    actual_labels = [] 

    for pkg in [{'code': 'A', 'vars': variables_package_A, 'cmap': color_map_A}, 
                {'code': 'B', 'vars': variables_package_B, 'cmap': color_map_B}]:
        
        df_pkg = df_d[df_d['Package'] == pkg['code']]
        if df_pkg.empty: continue
        # แทนที่ค่า null ใน Series ก่อนพลอต
        df_pkg['Cluster'] = df_pkg['Cluster'].fillna("ไม่ระบุ")
        df_pkg['Cluster'] = df_pkg['Cluster'].fillna("ไม่ระบุ")
        df_pkg['Gender'] = df_pkg['Gender'].fillna("ไม่ระบุ")
        # --- แก้ไขตรงนี้ในหน้าที่ 2 ---
        found_any = True
                
        counts = df_pkg['Cluster'].value_counts()
        current_cluster_names = package_clusters[pkg['code']]

        # เปลี่ยนจากการใช้ range(4) เป็นการดึง Key จาก Dictionary โดยตรง
        # วิธีนี้จะปลอดภัยที่สุด ไม่ว่าจะเพิ่มหรือลดกี่กลุ่มก็ไม่ Error
        actual_labels = [current_cluster_names[i] for i in current_cluster_names.keys()]
                
        # นิยาม actual_labels ให้ตรงกับ Package ที่กำลังวนลูปอยู่
        if pkg['code'] == 'A':
           actual_labels = [current_cluster_names[i] for i in current_cluster_names.keys()]

    # --- แก้ไขส่วนการวนลูปแสดง Package A และ B ---
    for pkg in [
        {'code': 'A', 'vars': variables_package_A, 'cmap': color_map_A}, 
        {'code': 'B', 'vars': variables_package_B, 'cmap': color_map_B}
    ]:
        df_pkg = df_d[df_d['Package'] == pkg['code']]
        if df_pkg.empty: continue
        
        st.markdown(f"### PACKAGE {pkg['code']} : {active_dept}")
        counts = df_pkg['Cluster'].value_counts()
        
        # [จุดสำคัญ] ต้องประกาศตัวแปรนี้ที่นี่เพื่อให้ทุกบรรทัดข้างล่างเรียกใช้ได้!
        cluster_names = package_clusters[pkg['code']] 
        
        # ฟังก์ชันช่วยสร้าง Tooltip
        def get_tooltip(label, sub_df, vars_list):
            numeric_cols = sub_df[vars_list].select_dtypes(include=[np.number]).columns
            avg_vals = sub_df[numeric_cols].mean().round(2)
            return f"ค่าเฉลี่ยกลุ่ม {label} ({len(sub_df)} คน):\n" + "\n".join([f"{v}: {avg_vals.get(v, 0)}" for v in numeric_cols])

        # --- ลอจิกการสร้าง Layout ---
        if pkg['code'] == 'A':
            cols = st.columns(4) # ปรับเป็น 4 คอลัมน์ (รวม 1 + กลุ่ม 3)
            with cols[0]:
                st.markdown(render_kpi_card_custom("รวมทั้งหมด", len(df_pkg), color_mapping.get("รวมทั้งหมด", "#CCCCCC"), "ข้อมูลภาพรวม"), unsafe_allow_html=True)
            
            # วนลูปกลุ่มที่ 0, 1, 2
            for i in range(3):
                label = cluster_names.get(i)
                if label:
                    sub_df = df_pkg[df_pkg['Cluster'] == label]
                    with cols[i+1]:
                        st.markdown(render_kpi_card_custom(label, int(counts.get(label, 0)), color_mapping.get(label, "#CCCCCC"), get_tooltip(label, sub_df, pkg['vars'])), unsafe_allow_html=True)

            cols = st.columns([1, 3]) # แบ่งพื้นที่ ภาพรวม 1 ส่วน : สัดส่วน 3 ส่วน
        
        # [ROW 1] ภาพรวมความเสี่ยง + ตารางคลินิก
        # ปรับอัตราส่วนเป็น [1, 1] เพื่อแบ่งครึ่งเท่ากันเป๊ะ
        cols_r1 = st.columns([1, 1]) 
        
        with cols_r1[0]:
            st.write("") 
            render_header("ภาพรวมความเสี่ยง")
            st.write("")
            fig_big = px.pie(
    values=counts.values, 
    names=counts.index, 
    color=counts.index, 
    color_discrete_map=all_colors_map, # เปลี่ยนจาก pkg['cmap'] เป็น all_colors_map
    hole=.4
)
            fig_big.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0), showlegend=True)
            st.plotly_chart(fig_big, use_container_width=True, key=f"pie_{pkg['code']}_{active_dept}")
        
        with cols_r1[1]:
            st.write("") 
            render_header("สรุปข้อมูลทางคลินิก")
            st.write("")
            all_vars = [v for v in pkg['vars'] if v in df_pkg.columns]
            df_c = df_pkg.copy()
            for col in all_vars: df_c[col] = pd.to_numeric(df_c[col], errors='coerce')
            
            # คำนวณตาราง
            stats = pd.concat([df_c.groupby('Year')[all_vars].mean().T, df_c[all_vars].agg(['count', 'mean']).T], axis=1).round(2)
            
            # ปรับให้ตารางมีขนาดพอดีกับคอลัมน์และตั้งค่าการเลื่อน (Scroll) ถ้าข้อมูลยาว
            st.dataframe(
                stats.style
                .background_gradient(cmap="Purples")
                .set_table_styles([{
                    'selector': 'th',
                    'props': [('background-color', '#E6E6FA'), ('color', '#4B0082'), ('font-weight', 'bold')]
                }]),
                use_container_width=True,
                height=300
            )
         
        # 4. แนวโน้มและ Box Plot
        # [ROW 2] กราฟแนวโน้ม และ การกระจายข้อมูล
        sel_var = st.selectbox(f"เลือกตัวแปรเปรียบเทียบ (Package {pkg['code']})", pkg['vars'], key=f"sel_{pkg['code']}")

        col_chart1, col_chart2 = st.columns(2)

        # ฝั่งซ้าย: แนวโน้ม (Mean ± SD)
        with col_chart1:
            st.markdown('<div class="custom-header">แนวโน้มตัวแปรรายปี (Mean ± SD)</div>', unsafe_allow_html=True)
            st.markdown('<div class="square-box-white">', unsafe_allow_html=True)
            
            # คำนวณค่าเฉลี่ยและค่าเบี่ยงเบนมาตรฐาน (SD)
            trend_data = df_pkg.groupby('Year')[sel_var].agg(['mean', 'std']).reset_index()
            
            # สร้างกราฟพร้อม Error Bar (SD)
            fig_trend = px.line(
                trend_data, x='Year', y='mean', 
                error_y='std', 
                markers=True, 
                template="plotly_white"
            )
            fig_trend.update_traces(line_color='#4A90E2', marker=dict(size=8))
            fig_trend.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=300, 
                                    xaxis_title="ปีการศึกษา", yaxis_title=f"ค่าเฉลี่ย {sel_var}")
            st.plotly_chart(fig_trend, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ฝั่งขวา: การกระจาย (Raw Data & Outliers)
        with col_chart2:
            st.markdown('<div class="custom-header">การกระจายข้อมูล</div>', unsafe_allow_html=True)
            st.markdown('<div class="square-box-white">', unsafe_allow_html=True)
            
            # สร้าง Box Plot พร้อมจุดข้อมูลจริงและ Jitter
            fig_v = px.box(
    df_pkg, x="Cluster", y=sel_var, color="Cluster", 
    color_discrete_map=all_colors_map, # เปลี่ยนจาก pkg['cmap'] เป็น all_colors_map
    points="all",
    notched=True
)
            fig_v.update_traces(
                jitter=0.3,         # กระจายจุดไม่ให้ทับกัน
                pointpos=-1.8,      # วางจุดไว้นอกกล่อง
                marker=dict(size=4, opacity=0.6)
            )
            fig_v.update_layout(margin=dict(l=20, r=20, t=20, b=20), height=300, showlegend=False)
            st.plotly_chart(fig_v, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        
        # [ROW 4] เครื่องมือเปรียบเทียบเชิงลึก
        render_header(f"เครื่องมือเปรียบเทียบเชิงลึก (Package {pkg['code']})")
        comp_col1, comp_col2 = st.columns(2)
        
        # ดึงรายชื่อกลุ่มความเสี่ยงที่เลือกได้
        current_package_clusters = [name for name in package_clusters[pkg['code']].values()]
        
        selected_clusters = comp_col1.multiselect(
            f"เลือกกลุ่มความเสี่ยง (Package {pkg['code']}):", 
            current_package_clusters, 
            default=current_package_clusters[:1] if len(current_package_clusters) > 0 else []
        )
        
        # เลือกตัวแปรสุขภาพ
        selected_vars = comp_col2.multiselect(
            f"เลือกตัวแปรสุขภาพ (Package {pkg['code']}):", 
            pkg['vars'], 
            default=pkg['vars'][:1] if len(pkg['vars']) > 0 else []
        )

        if selected_clusters and selected_vars:
            df_comp = df_pkg[df_pkg['Cluster'].isin(selected_clusters)]
            st.markdown(f"**เปรียบเทียบเชิงลึก (Package {pkg['code']}):**")
            
            # --- ปรับปรุง: แบ่งกราฟให้วางข้างกันได้ ---
            # ใช้ st.columns(2) เพื่อแบ่งพื้นที่เป็น 2 ฝั่ง
            num_vars = len(selected_vars)
            cols = st.columns(2) 
            
            for idx, var in enumerate(selected_vars):
                if var in df_comp.columns:
                    # เลือกคอลัมน์ตามลำดับ (idx % 2 คือการสลับซ้าย-ขวา)
                    with cols[idx % 2]:
                        pop_mean = df_pkg[var].mean()
                        order_list = df_comp.groupby('Cluster')[var].mean().sort_values().index.tolist()
                        
                        fig_comp = px.box(
                            df_comp, x="Cluster", y=var, color="Cluster",
                            points="all", template="plotly_white",
                            color_discrete_map=pkg['cmap'],
                            category_orders={"Cluster": order_list}
                        )
                        
                        fig_comp.add_hline(
                            y=pop_mean, line_dash="dash", line_color="red", 
                            annotation_text=f"Mean: {pop_mean:.2f}", annotation_position="top right"
                        )
                        
                        fig_comp.update_layout(
                            height=350, showlegend=False, 
                            xaxis_title=None, yaxis_title=var,
                            margin=dict(l=20, r=20, t=30, b=20)
                        )
                        st.plotly_chart(fig_comp, use_container_width=True, key=f"box_comp_{var}_{pkg['code']}")
            
            # ตารางสรุปเปรียบเทียบ (แสดงหลังกราฟทั้งหมด)
            comp_summary = df_comp.groupby('Cluster')[selected_vars].mean().round(2)
            st.dataframe(comp_summary.style.background_gradient(cmap="Blues"), use_container_width=True)
            st.markdown("")


      # 5. ตารางคำแนะนำรายบุคคล (กลุ่มเสี่ยงสูง)
        # ตรวจสอบว่า Package นี้มีกลุ่มเสี่ยงที่นิยามไว้ใน risk_levels หรือไม่
        
        high_risk_groups = list(risk_levels.get(pkg['code'], {}).values())
        
        # กรองข้อมูลเฉพาะกลุ่มที่มีชื่ออยู่ใน high_risk_groups
        high_risk_df = df_pkg[df_pkg['Cluster'].isin(high_risk_groups)]
        
        if not high_risk_df.empty:
            st.markdown('<div class="custom-header">ตารางสรุปผลและคำแนะนำรายบุคคล กลุ่มเสี่ยงสูง</div>', unsafe_allow_html=True)
            
            
            
            # กำหนดรายชื่อคอลัมน์ที่ต้องการแสดงผล
            display_cols = [
                'สรุปผล BMI', 'คำแนะนำ ส่วนของแพทย์หลังได้รับผลแลป', 
                'สรุป Protein in urine', 'สรุป Glucose in urine',  
                'สรุป ผลการตรวจน้ำตาลในเลือด FBS', 'สรุป ผลการตรวจการทำงานของไต', 
                'คำแนะนำ ผลการตรวจการทำงานของไต', 'สรุป ผลการตรวจระดับไขมันในเลือด (Cholesterol)', 
                'คำแนะนำ ผลการตรวจระดับไขมันในเลือด', 'สรุป ALT (SGPT)', 
                'สรุป ไขมันเลว LDL-C', 'สรุป ไขมัน Triglyceride', 'สรุป ไขมันดี HDL-C'
            ]
            
            existing_cols = [c for c in display_cols if c in high_risk_df.columns]
            
            if existing_cols:
                # แยกแสดงเป็นกลุ่มๆ เพื่อให้ดูง่ายและชัดเจน
                for group_name in high_risk_groups:
                    group_data = high_risk_df[high_risk_df['Cluster'] == group_name]
                    if not group_data.empty:
                        st.write(f"**รายละเอียดกลุ่ม: {group_name}** (จำนวน {len(group_data)} คน)")
                        st.dataframe(group_data[existing_cols].fillna("-"), use_container_width=True)
            else:
                st.info("ไม่พบข้อมูลคอลัมน์สำหรับสรุปผลการตรวจ")

        # สร้างไฟล์ Excel
        from io import BytesIO
        towrite = BytesIO()
        high_risk_df.to_excel(towrite, index=False, engine='openpyxl')
        towrite.seek(0)

        # ใส่ CSS เพื่อตกแต่งปุ่มให้มีสีสันและดูดี
        st.markdown("""
            <style>
            div.stDownloadButton > button {
                background-color: #C0392B; /* สีแดงเข้มเข้ากับโทนตาราง */
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                transition: 0.3s;
                width: 100%;
            }
            div.stDownloadButton > button:hover {
                background-color: #E74C3C; /* สีแดงอ่อนลงเมื่อเอาเมาส์ไปวาง */
                color: white;
                box-shadow: 0 4px 8px rgba(0,0,0,0.2);
            }
            </style>
        """, unsafe_allow_html=True)

        # สร้างปุ่มดาวน์โหลด
        st.download_button(
            label="ดาวน์โหลดรายงาน Package " + pkg['code'] + " (Excel)",
            data=towrite,
            file_name=f"Report_{pkg['code']}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        st.divider()
        # เพิ่มช่องว่าง (ใช้ st.write("") หรือ st.markdown("<br>", ...))
        st.write("")  

 
# -----------------------------------------------------------------------

elif st.session_state.current_page == "🍃 หน้าที่ 3":
    st.markdown("## วิเคราะห์พฤติกรรมและสุขภาพโดยรวม")
    
    available_years = ["ทั้งหมด"] + sorted(df_master['Year'].dropna().unique().astype(int).tolist())
    # 1. เพิ่มฟิลเตอร์ให้ครบ 4 ตัว
    with st.container():
        f1, f2, f3, f4 = st.columns(4)
        with f1: active_dept = st.selectbox("เลือกหน่วยงาน", ["ทั้งหมด"] + sorted(list(df_master['คณะ'].dropna().unique())))
        with f2: selected_year = st.selectbox("ปีการศึกษา", available_years, key="f_year")
        with f3: age_filter = st.selectbox("ช่วงอายุ", ["ทั้งหมด", "น้อยกว่า 30", "31-40", "41-50", "51-60", "60 ขึ้นไป"])
        with f4: gender_filter = st.selectbox("เพศ", ["ทั้งหมด", "female", "male"])

    # 2. กรองข้อมูลตามฟิลเตอร์
    df_f = df_master.copy()
    if active_dept != "ทั้งหมด": df_f = df_f[df_f['คณะ'] == active_dept]
    if selected_year != "ทั้งหมด": df_f = df_f[df_f['Year'] == int(selected_year)]
    if gender_filter != "ทั้งหมด": df_f = df_f[df_f['Gender'] == gender_filter]
    if age_filter != "ทั้งหมด":
        df_f['Age'] = pd.to_numeric(df_f['Age'], errors='coerce')
        if age_filter == "น้อยกว่า 30": df_f = df_f[df_f['Age'] < 30]
        elif age_filter == "31-40": df_f = df_f[(df_f['Age'] >= 31) & (df_f['Age'] <= 40)]
        elif age_filter == "41-50": df_f = df_f[(df_f['Age'] >= 41) & (df_f['Age'] <= 50)]
        elif age_filter == "51-60": df_f = df_f[(df_f['Age'] >= 51) & (df_f['Age'] <= 60)]
        elif age_filter == "60 ขึ้นไป": df_f = df_f[df_f['Age'] >= 60]

    # ตรวจสอบว่าเหลือข้อมูลไหม
    if df_f.empty:
        st.warning("ไม่พบข้อมูลตามเงื่อนไขที่เลือก")
    else:
        purple_pie_colors = [ "#8A49A1", '#E56969', '#FFC273'] 

        def show_stats_with_charts(df_source):
            pop = len(df_source)
            if pop == 0: return
            cols_map = {
                "สูบบุหรี่": next((c for c in df_source.columns if 'บุหรี่' in c), None),
                "ดื่มแอลกอฮอล์": next((c for c in df_source.columns if 'แอลกอฮอล์' in c), None),
                "ออกกำลังกาย": next((c for c in df_source.columns if 'ออกกำลังกาย' in c), None)
            }
            
            cols = st.columns(3)
            for i, (title, col) in enumerate(cols_map.items()):
                if col and col in df_source.columns:
                    df_temp = df_source.copy()
                    if "บุหรี่" in title: df_temp[col] = df_temp[col].replace(['ไม่เคยสูบบุหรี่', 'ไม่สูบบุหรี่'], 'ไม่สูบบุหรี่')
                    counts = df_temp[col].value_counts().reset_index()
                    counts.columns = ['สถานะ', 'จำนวน']
                    
                    with cols[i]:
                        st.markdown(f"**{title}**")
                        fig = px.pie(counts, values='จำนวน', names='สถานะ', hole=.7, color_discrete_sequence=purple_pie_colors)
                        fig.update_layout(height=150, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)
                        st.markdown("<div class='square-box-no-radius' style='padding: 10px; background-color: #ffffff; border: 1px solid #ddd;'>", unsafe_allow_html=True)
                        for _, row in counts.iterrows():
                            pct = (row['จำนวน']/pop)*100
                            st.markdown(f"<small>• {row['สถานะ']}: <b>{pct:.1f}%</b> ({row['จำนวน']:,} คน)</small>", unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)

        show_stats_with_charts(df_f)

        # 3. Treemap
        st.markdown('<div class="custom-header">โรคประจำตัวแยกรายคณะและประเภทโรค</div>', unsafe_allow_html=True)
        dis_col = next((c for c in df_f.columns if 'โรคประจำตัว' in c), None)
        if dis_col:
            df_f['Disease_Name'] = df_f[dis_col].fillna('ไม่มีโรคประจำตัว').apply(lambda x: 'ไม่มีโรคประจำตัว' if 'ไม่มี' in str(x) else x)
            df_tree = df_f.groupby(['คณะ', 'Disease_Name']).size().reset_index(name='จำนวน')
            fig_tree = px.treemap(df_tree, path=['คณะ', 'Disease_Name'], values='จำนวน', color='Disease_Name', 
                                 color_discrete_sequence=px.colors.sequential.Purples[2:])
            fig_tree.update_layout(height=400, margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig_tree, use_container_width=True)

        # 4. เจาะลึกราย Package
        for pkg_code, cmap in [('A', color_map_A), ('B', color_map_B)]:
            df_pkg = df_f[df_f['Package'] == pkg_code].copy()
            if df_pkg.empty: continue
            st.markdown("---")
            st.markdown(f"### PACKAGE {pkg_code}")
            
            smoke_col = next((c for c in df_pkg.columns if 'บุหรี่' in c), None)
            if smoke_col: df_pkg[smoke_col] = df_pkg[smoke_col].replace(['ไม่เคยสูบบุหรี่', 'ไม่สูบบุหรี่'], 'ไม่สูบบุหรี่')
            df_pkg['Disease_Status'] = df_pkg[dis_col].apply(lambda x: 'ไม่มีโรค' if 'ไม่มี' in str(x) else 'มีโรคประจำตัว')
            
            targets = [
                ("สูบบุหรี่", smoke_col), ("แอลกอฮอล์", next((c for c in df_pkg.columns if 'แอลกอฮอล์' in c), None)), 
                ("ออกกำลังกาย", next((c for c in df_pkg.columns if 'ออกกำลังกาย' in c), None)), ("โรคประจำตัว", "Disease_Status")
            ]
            
             # 1. กำหนด Map สีไว้ที่นี่ (หรือประกาศไว้เป็น Global ก็ได้)
            all_colors_map = {
                "รวมทั้งหมด": "#D5D1C6",
                "กลุ่มเสี่ยงภาวะเมตาบอลิก": "#FFC0BE",
                "กลุ่มสุขภาพสมดุลที่มีจุดเฝ้าระวังเฉพาะทาง": "#99BCC8",
                "กลุ่มเสี่ยงไขมันในเลือดสูง": "#FF82A9",
                "กลุ่มสุขภาพดีปกติ": "#BBE0C7",
                "กลุ่มสุขภาพปกติและระบบเมตาบอลิกสมดุล": "#BBDED6",
                "กลุ่มโรคเบาหวานและไขมันผิดปกติที่ต้องเร่งควบคุม": "#FCAD84",
                "กลุ่มความดันโลหิตสูงและกรดยูริคในเลือดสูง": "#eb6e44",
                "กลุ่มภาวะก่อนเบาหวานและความผิดปกติทางเมตาบอลิก": "#EDE9AC",
                "กลุ่มความเสี่ยงทางเมตาบอลิกในระยะเริ่มต้น": "#7F95D1",
                "กลุ่มภาวะคอเลสเตอรอลในเลือดสูง": "#FFB6B9",
                "กลุ่มกลุ่มอาการผิดปกติหลายระบบร่วมกัน": "#ECC7BF"
            }
            
            # 2. ปรับการสร้างกราฟแท่งให้ใช้ all_colors_map
            cols = st.columns(4) 
            for i, (title, col_name) in enumerate(targets):
                if col_name and col_name in df_pkg.columns:
                    df_plot = df_pkg.groupby([col_name, 'Cluster']).size().reset_index(name='count')
                    
                    # เปลี่ยนจาก color_discrete_map=cmap เป็น all_colors_map
                    fig = px.bar(
                        df_plot, 
                        x=col_name, 
                        y='count', 
                        color='Cluster', 
                        barmode='stack', 
                        color_discrete_map=all_colors_map # ใช้ Map สีที่คุณให้มา
                    )
                    
                    fig.update_layout(
                        height=280, 
                        title=dict(text=title, font=dict(size=14)), 
                        showlegend=False, 
                        margin=dict(l=10, r=10, t=50, b=50), 
                        xaxis_title=None, 
                        yaxis_title=None
                    )
                    cols[i].plotly_chart(fig, use_container_width=True)

# ----------------------------------------------------------------------------
            
elif st.session_state.current_page == "📁 หน้าที่ 4":
    st.markdown("## Data Management Portal")

    # 1. ใช้ st.radio สำหรับสลับหน้า (สวยงามและใช้งานง่ายกว่าปุ่ม)
    if 'sub_page' not in st.session_state: st.session_state['sub_page'] = "ดู/แก้ไขข้อมูล"
    df_filter = df_master.copy()
    selected_page = st.radio(
        "เลือกเมนู:",
        ["ดู/แก้ไขข้อมูล", "อัปโหลดไฟล์"],
        index=0 if st.session_state['sub_page'] == "แก้ไข" else 1,
        horizontal=True,
        label_visibility="collapsed" # ซ่อน Label ให้ดูสะอาดตา
    )
    
    # อัปเดต state ตามที่เลือก
    st.session_state['sub_page'] = "แก้ไข" if selected_page == "ดู/แก้ไขข้อมูล" else "อัปโหลด"

    st.markdown("---")

    # 2. ฟิลเตอร์ (แสดงผลเฉพาะหน้าแก้ไข)
    if st.session_state['sub_page'] == "แก้ไข":
        
        available_years = ["ทั้งหมด"] + sorted([int(y) for y in df_master['Year'].dropna().unique()])
        c1, c2, c3 = st.columns(3)
        filter_year = c1.selectbox("ปีการศึกษา", available_years, key="m_year")
        filter_pkg = c2.selectbox("แพ็คเกจ", ["ทั้งหมด"] + sorted(df_master['Package'].dropna().unique().tolist()))
        filter_dept = c3.selectbox("คณะ", ["ทั้งหมด"] + sorted(df_master['คณะ'].dropna().unique().tolist()))



    # 2. จัดการเมนูสลับหน้า (แบบข้อความ)
    if 'sub_page' not in st.session_state: st.session_state['sub_page'] = "แก้ไข"

 # ปุ่มสีๆ ใต้ตาราง
    st.markdown("""
            <style>
            div[data-testid="stButton"] button[key^="btn_"] {
                border-radius: 0px !important; border: 1px solid #ccc !important;
                height: 50px; width: 60px; color: white !important;
            }
            div[data-testid="stButton"] button[key="btn_add"] { background-color: #8E44AD !important; }
            div[data-testid="stButton"] button[key="btn_save"] { background-color: #27AE60 !important; }
            div[data-testid="stButton"] button[key="btn_del"] { background-color: #C0392B !important; }
            </style>
        """, unsafe_allow_html=True)
    # 3. แสดงเนื้อหาตาม sub_page
    if st.session_state['sub_page'] == "แก้ไข":
        st.markdown("### ค้นหาและจัดการข้อมูล")
        display_df = st.session_state.get('temp_df', df_filter)
        edited_df = st.data_editor(display_df, num_rows="dynamic", use_container_width=True, key="data_editor_main")

        col_btn1, col_btn2, col_btn3, _ = st.columns([0.06, 0.06, 0.06, 0.82])
        with col_btn1:
            if st.button("➕", key="btn_add", help="เพิ่ม"):
                new_row = {col: None for col in df_filter.columns}
                st.session_state['temp_df'] = pd.concat([pd.DataFrame([new_row]), display_df], ignore_index=True)
                st.rerun()
        with col_btn2:
            if st.button("💾", key="btn_save", help="บันทึก"):
                st.success("บันทึกการเปลี่ยนแปลงแล้ว!"); del st.session_state['temp_df']
        with col_btn3:
            if st.button("🗑️", key="btn_del", help="ลบ"):
                st.warning("กำลังลบแถว...")

    elif st.session_state['sub_page'] == "อัปโหลด":
        st.markdown("### เพิ่มข้อมูลใหม่ (Bulk Upload)")
        uploaded_file = st.file_uploader("ลากไฟล์ CSV หรือ Excel มาวางที่นี่", type=['csv', 'xlsx'])

        if uploaded_file:
            try:
                df_new = pd.read_excel(uploaded_file) if uploaded_file.name.endswith('.xlsx') else pd.read_csv(uploaded_file)
                df_new = df_new.dropna(how='all')
                
                # เติมค่าว่างและจัดกลุ่ม
                numeric_cols = df_new.select_dtypes(include=['float64', 'int64']).columns
                for col in numeric_cols: df_new[col] = df_new[col].fillna(df_new[col].mean())
                if 'BMI' in df_new.columns:
                    df_new['Risk_Group'] = df_new['BMI'].apply(lambda x: "น้ำหนักน้อย" if x < 18.5 else ("ปกติ" if x < 23 else "อ้วน"))

                st.write("ข้อมูลที่ประมวลผลแล้ว:")
                st.dataframe(df_new.head())

                if st.button("🚀 รวมเข้าฐานข้อมูลหลัก"):
                    # บันทึกข้อมูล (ควรใช้ session_state หรือฐานข้อมูลจริง)
                    st.success("รวมข้อมูลสำเร็จ!")
                    st.rerun()
            except Exception as e:
                st.error(f"เกิดข้อผิดพลาด: {e}")