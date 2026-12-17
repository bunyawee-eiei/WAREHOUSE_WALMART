# ตกแต่ง CSS สไตล์ Walmart Signature (น้ำเงินเข้ม - เหลืองทอง)
st.markdown("""
<style>
    .stApp { background-color: #f2f6fa; }
    [data-testid="stSidebar"] { background-color: #002e5d; }
    [data-testid="stSidebar"] * { color: #f0f6fc !important; }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #d6e4f0;
        border-left: 5px solid #ffc220;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 6px rgba(0, 46, 93, 0.06);
    }
    div[data-testid="stMetric"] label { color: #486581 !important; font-weight: 600; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #002e5d !important; }
    h1, h2, h3 { color: #002e5d; }
    .stButton > button, .stDownloadButton > button {
        background-color: #0071ce;
        color: white;
        border-radius: 8px;
        border: none;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #002e5d;
        color: #ffc220;
    }
</style>
""", unsafe_allow_html=True)

# ชุดสีกราฟ Walmart Signature
TEAL_PALETTE = ['#002e5d', '#0071ce', '#38bdf8', '#ffc220', '#f59e0b', '#64748b', '#93c5fd']