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

# ชุดสีกราฟโทน Lighter Air Blue & Soft Golden
PALETTE = ['#3a5a78', '#5c85ad', '#8bb0d1', '#ffd166', '#f4b942', '#b5d0e6', '#ffe699']

# ดึงข้อมูลจาก DuckDB
@st.cache_data
def load_data():
    con = duckdb.connect('walmart_dw.duckdb', read_only=True)
    query = """
    SELECT
        f.row_id,
        f.order_id,
        d_ord.full_date AS order_date,
        d_ord.year,
        d_ord.quarter,
        d_ord.month,
        d_ord.month_name,
        d_shp.full_date AS ship_date,
        p.product_name,
        p.product_category,
        p.product_sub_category,
        p.product_container,
        c.customer_name,
        c.customer_segment,
        c.customer_age,
        l.city,
        l.state,
        l.region,
        l.zip_code,
        sh.ship_mode,
        sh.order_priority,
        f.order_quantity,
        f.sales,
        f.discount,
        f.profit,
        f.shipping_cost,
        f.unit_price,
        f.product_base_margin
    FROM main_warehouse.fact_sales f
    LEFT JOIN main_warehouse.dim_date d_ord ON f.order_date_key = d_ord.date_key
    LEFT JOIN main_warehouse.dim_date d_shp ON f.ship_date_key = d_shp.date_key
    LEFT JOIN main_warehouse.dim_product p ON f.product_key = p.product_key
    LEFT JOIN main_warehouse.dim_customer c ON f.customer_key = c.customer_key
    LEFT JOIN main_warehouse.dim_location l ON f.location_key = l.location_key
    LEFT JOIN main_warehouse.dim_shipping sh ON f.shipping_key = sh.shipping_key
    """
    df = con.execute(query).df()
    con.close()
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['ship_date'] = pd.to_datetime(df['ship_date'])
    df['shipping_days'] = (df['ship_date'] - df['order_date']).dt.days
    return df

df = load_data()

# Sidebar เมนู 7 หน้า
st.sidebar.markdown("## 🛒 Walmart Retail")
st.sidebar.caption("Data Management & Analytics")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "MENU",
    [
        "1. Dashboard",
        "2. Product Management",
        "3. Customer Management",
        "4. Sales Management",
        "5. Shipping Management",
        "6. Data Analytics",
        "7. Reports"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")
years = sorted(df['year'].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("Year", years, default=years)

categories = sorted(df['product_category'].dropna().unique().tolist())
selected_cats = st.sidebar.multiselect("Category", categories, default=categories)

regions = sorted(df['region'].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

filtered_df = df[
    (df['year'].isin(selected_years)) &
    (df['product_category'].isin(selected_cats)) &
    (df['region'].isin(selected_regions))
]

# 1. Dashboard
if menu == "1. Dashboard":
    st.title("Retail Sales Dashboard")
    st.caption("ภาพรวมยอดขาย กำไร และจำนวนรายการขายจากฐานข้อมูล Data Warehouse")

    total_sales = filtered_df['sales'].sum()
    total_profit = filtered_df['profit'].sum()
    profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
    total_qty = filtered_df['order_quantity'].sum()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Sales", f"${total_sales:,.2f}")
    k2.metric("Total Profit", f"${total_profit:,.2f}")
    k3.metric("Profit Margin", f"{profit_margin:.2f}%")
    k4.metric("Units Sold", f"{total_qty:,}")

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns([2, 1])
    with c1:
        monthly = filtered_df.groupby(['year', 'month'])[['sales', 'profit']].sum().reset_index()
        monthly['period'] = monthly['year'].astype(str) + '-' + monthly['month'].astype(str).str.zfill(2)
        fig_monthly = px.bar(
            monthly, x='period', y=['sales', 'profit'], barmode='group',
            title="Monthly Sales and Profit",
            color_discrete_sequence=['#3a5a78', '#ffd166']
        )
        fig_monthly.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        st.plotly_chart(fig_monthly, use_container_width=True)

    with c2:
        cat_sales = filtered_df.groupby('product_category')['sales'].sum().reset_index()
        fig_cat = px.pie(
            cat_sales, values='sales', names='product_category', hole=0.5,
            title="Sales by Category",
            color_discrete_sequence=PALETTE
        )
        fig_cat.update_layout(paper_bgcolor='white')
        st.plotly_chart(fig_cat, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        reg_sales = filtered_df.groupby('region')['sales'].sum().reset_index()
        fig_reg = px.bar(
            reg_sales, x='region', y='sales',
            title="Sales by Region", color='region',
            color_discrete_sequence=PALETTE
        )
        fig_reg.update_layout(plot_bgcolor='white', paper_bgcolor='white', showlegend=False)
        st.plotly_chart(fig_reg, use_container_width=True)

    with c4:
        seg_sales = filtered_df.groupby('customer_segment')['sales'].sum().reset_index()
        fig_seg = px.bar(
            seg_sales, x='customer_segment', y='sales',
            title="Sales by Customer Segment", color='customer_segment',
            color_discrete_sequence=PALETTE
        )
        fig_seg.update_layout(plot_bgcolor='white', paper_bgcolor='white', showlegend=False)
        st.plotly_chart(fig_seg, use_container_width=True)

# 2. Product Management
elif menu == "2. Product Management":
    st.title("Product List")
    st.caption("ค้นหาและดูรายละเอียดสินค้า หมวดหมู่ และประสิทธิภาพการขาย")

    col_s, col_c = st.columns([2, 1])
    with col_s:
        search = st.text_input("🔍 ค้นหาชื่อสินค้า (Product Name)")
    with col_c:
        sub_cats = sorted(filtered_df['product_sub_category'].unique())
        sel_sub = st.multiselect("Sub-Category", sub_cats, default=sub_cats)

    prod_df = filtered_df[filtered_df['product_sub_category'].isin(sel_sub)].groupby(
        ['product_name', 'product_category', 'product_sub_category', 'product_container']
    ).agg(
        unit_price=('unit_price', 'mean'),
        total_sales=('sales', 'sum'),
        total_profit=('profit', 'sum'),
        units_sold=('order_quantity', 'sum')
    ).reset_index().sort_values('total_sales', ascending=False)

    if search:
        prod_df = prod_df[prod_df['product_name'].str.contains(search, case=False, na=False)]

    k1, k2, k3 = st.columns(3)
    k1.metric("จำนวนสินค้าที่พบ", f"{len(prod_df):,} รายการ")
    k2.metric("ยอดขายรวม", f"${prod_df['total_sales'].sum():,.2f}")
    k3.metric("จำนวนชิ้นที่ขายได้", f"{prod_df['units_sold'].sum():,} ชิ้น")

    st.dataframe(prod_df, use_container_width=True, hide_index=True)

# 3. Customer Management
elif menu == "3. Customer Management":
    st.title("Customer Management")
    st.caption("ค้นหาและดูข้อมูลลูกค้า รวมถึงข้อมูลกลุ่มลูกค้าตาม Dataset")

    col_s, col_seg = st.columns([2, 1])
    with col_s:
        cust_search = st.text_input("🔍 ค้นหาชื่อลูกค้า (Customer Name)")
    with col_seg:
        segs = sorted(filtered_df['customer_segment'].unique())
        sel_seg = st.multiselect("Customer Segment", segs, default=segs)

    cust_df = filtered_df[filtered_df['customer_segment'].isin(sel_seg)].groupby(
        ['customer_name', 'customer_segment', 'customer_age'], dropna=False
    ).agg(
        total_orders=('order_id', 'nunique'),
        total_sales=('sales', 'sum'),
        total_profit=('profit', 'sum'),
        units_bought=('order_quantity', 'sum')
    ).reset_index().sort_values('total_sales', ascending=False)

    if cust_search:
        cust_df = cust_df[cust_df['customer_name'].str.contains(cust_search, case=False, na=False)]

    k1, k2, k3 = st.columns(3)
    k1.metric("จำนวนลูกค้าทั้งหมด", f"{cust_df['customer_name'].nunique():,} ราย")
    k2.metric("ยอดซื้อเฉลี่ยต่อราย", f"${cust_df['total_sales'].mean():,.2f}" if len(cust_df) > 0 else "$0")
    k3.metric("จำนวนออเดอร์รวม", f"{cust_df['total_orders'].sum():,} ออเดอร์")

    st.dataframe(cust_df, use_container_width=True, hide_index=True)

# 4. Sales Management
elif menu == "4. Sales Management":
    st.title("Sales Management")
    st.caption("ดูรายการขาย รายละเอียดคำสั่งซื้อ วันที่ขาย จำนวนสินค้า ยอดขาย และกำไร")

    order_search = st.text_input("🔍 ค้นหา Order ID หรือชื่อลูกค้า")
    sales_df = filtered_df[[
        'order_id', 'order_date', 'customer_name', 'product_name',
        'product_category', 'order_quantity', 'unit_price', 'discount', 'sales', 'profit'
    ]].sort_values('order_date', ascending=False)

    if order_search:
        sales_df = sales_df[
            sales_df['order_id'].astype(str).str.contains(order_search, case=False, na=False) |
            sales_df['customer_name'].str.contains(order_search, case=False, na=False)
        ]

    st.metric("จำนวนรายการที่แสดง", f"{len(sales_df):,} รายการ")
    st.dataframe(sales_df.head(500), use_container_width=True, hide_index=True)
    st.caption("แสดง 500 รายการล่าสุดเพื่อความรวดเร็ว")

# 5. Shipping Management
elif menu == "5. Shipping Management":
    st.title("Shipping Management")
    st.caption("ดูข้อมูลการจัดส่ง รูปแบบการจัดส่ง ค่าขนส่ง และวันที่จัดส่ง")

    avg_days = filtered_df['shipping_days'].mean()
    avg_cost = filtered_df['shipping_cost'].mean()
    total_ship_cost = filtered_df['shipping_cost'].sum()

    k1, k2, k3 = st.columns(3)
    k1.metric("Avg. Shipping Time", f"{avg_days:.1f} DAYS")
    k2.metric("Avg. Shipping Cost", f"${avg_cost:,.2f}")
    k3.metric("Total Shipping Cost", f"${total_ship_cost:,.2f}")

    c1, c2 = st.columns(2)
    with c1:
       ship_mode_df = filtered_df.groupby('ship_mode').agg(
            orders=('order_id', 'nunique'),
            avg_cost=('shipping_cost', 'mean'),
            avg_days=('shipping_days', 'mean')
        ).reset_index()