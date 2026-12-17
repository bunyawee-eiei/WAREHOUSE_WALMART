import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="Walmart Retail System",
    page_icon="🛒",
    layout="wide"
)

# ตกแต่ง CSS โทน Lighter Air Blue & Soft Golden (น้ำเงินอ่อนละมุน - เหลืองทองนวล)
st.markdown("""
<style>
    /* พื้นหลังหลักขาวอมฟ้าน้ำแข็งบางๆ สบายตา */
    .stApp { background-color: #f4f7fa; }
    
    /* Sidebar สีน้ำเงินอ่อนลง (Slate Steel Blue) */
    [data-testid="stSidebar"] { background-color: #3a5a78; }
    [data-testid="stSidebar"] * { color: #f8fafc !important; }
    
    /* การ์ดตัวเลข KPI ขอบเหลืองทองนวล สะอาดตา */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #ffd166;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 12px rgba(58, 90, 120, 0.06);
    }
    div[data-testid="stMetric"] label { color: #64748b !important; font-weight: 600; letter-spacing: 0.3px; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #2b4560 !important; font-weight: 700; }
    
    /* หัวข้อสีน้ำเงินเทาเข้ม อ่านง่ายไม่แสบตา */
    h1, h2, h3 { color: #2b4560; font-weight: 700; }
    
    /* ปุ่มกดและปุ่มดาวน์โหลดสีน้ำเงินอ่อน ตัดตัวหนังสือเหลืองทองนวล */
    .stButton > button, .stDownloadButton > button {
        background-color: #3a5a78;
        color: #ffd166;
        border: 1px solid #ffd166;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #ffd166;
        color: #2b4560;
        border: 1px solid #ffd166;
        box-shadow: 0 2px 8px rgba(255, 209, 102, 0.35);
    }
</style>
""", unsafe_allow_html=True)

# ชุดสีกราฟโทน Lighter Air Blue & Soft Golden (น้ำเงินหลายเฉดโทนอ่อน + เหลืองทองนวล)
PALETTE = [
    '#3a5a78',  # Slate Steel Blue (น้ำเงินหลัก)
    '#5c85ad',  # Medium Air Blue (น้ำเงินกลาง)
    '#8bb0d1',  # Soft Sky Blue (ฟ้าอ่อน)
    '#ffd166',  # Soft Golden (เหลืองทองนวล)
    '#f4b942',  # Warm Honey (เหลืองน้ำผึ้ง)
    '#b5d0e6',  # Pale Ice Blue (ฟ้าน้ำแข็งอ่อน)
    '#ffe699'   # Soft Cream Yellow (เหลืองครีมอ่อน)
]