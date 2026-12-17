import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="Walmart Retail Analytics",
    page_icon="🛒",
    layout="wide"
)

# ฟังก์ชันดึงข้อมูลจาก Data Warehouse (DuckDB)
@st.cache_data
def load_data():
    con = duckdb.connect('walmart_dw.duckdb', read_only=True)
    query = """
    SELECT
        f.row_id,
        f.order_id,
        d.full_date AS order_date,
        d.year,
        d.quarter,
        d.month,
        d.month_name,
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
    LEFT JOIN main_warehouse.dim_date d ON f.order_date_key = d.date_key
    LEFT JOIN main_warehouse.dim_product p ON f.product_key = p.product_key
    LEFT JOIN main_warehouse.dim_customer c ON f.customer_key = c.customer_key
    LEFT JOIN main_warehouse.dim_location l ON f.location_key = l.location_key
    LEFT JOIN main_warehouse.dim_shipping sh ON f.shipping_key = sh.shipping_key
    """
    df = con.execute(query).df()
    con.close()
    df['order_date'] = pd.to_datetime(df['order_date'])
    return df

df = load_data()

# เมนูด้านซ้าย (Sidebar)
st.sidebar.title("🛒 Walmart Retail DW")
st.sidebar.markdown("---")
menu = st.sidebar.radio(
    "เลือกหน้าจัดการข้อมูล",
    [
        "📊 Dashboard",
        "📦 Product Management",
        "👥 Customer Management",
        "🧾 Sales Management",
        "📈 Sales Reports",
        "🔍 Analytics"
    ]
)

st.sidebar.markdown("---")
# ตัวกรองข้อมูลร่วม (Filter)
years = sorted(df['year'].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("เลือกปี (Year)", years, default=years)

regions = sorted(df['region'].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("เลือกภูมิภาค (Region)", regions, default=regions)

# กรองข้อมูล
filtered_df = df[
    (df['year'].isin(selected_years)) &
    (df['region'].isin(selected_regions))
]

# =========================================================
# 1. หน้า Dashboard (ภาพรวมยอดขาย)
# =========================================================
if menu == "📊 Dashboard":
    st.title("Retail Sales Dashboard")
    st.caption("ภาพรวมยอดขาย กำไร และจำนวนรายการขายจาก Data Warehouse")

    # KPI Cards
    total_sales = filtered_df['sales'].sum()
    total_profit = filtered_df['profit'].sum()
    profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
    total_qty = filtered_df['order_quantity'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sales", f"${total_sales:,.2f}")
    col2.metric("Total Profit", f"${total_profit:,.2f}")
    col3.metric("Profit Margin", f"{profit_margin:.2f}%")
    col4.metric("Units Sold", f"{total_qty:,}")

    st.markdown("---")

    # กราฟแถวที่ 1
    c1, c2 = st.columns([2, 1])
    with c1:
        monthly = filtered_df.groupby(['year', 'month'])[['sales', 'profit']].sum().reset_index()
        monthly['period'] = monthly['year'].astype(str) + '-' + monthly['month'].astype(str).str.zfill(2)
        fig_monthly = px.bar(
            monthly, x='period', y=['sales', 'profit'],
            barmode='group', title="Monthly Sales and Profit"
        )
        st.plotly_chart(fig_monthly, use_container_width=True)

    with c2:
        cat_sales = filtered_df.groupby('product_category')['sales'].sum().reset_index()
        fig_cat = px.pie(
            cat_sales, values='sales', names='product_category',
            hole=0.45, title="Sales by Category"
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    # กราฟแถวที่ 2
    c3, c4 = st.columns(2)
    with c3:
        reg_sales = filtered_df.groupby('region')[['sales', 'profit']].sum().reset_index()
        fig_reg = px.bar(reg_sales, x='region', y='sales', color='region', title="Sales by Region")
        st.plotly_chart(fig_reg, use_container_width=True)
    with c4:
        seg_sales = filtered_df.groupby('customer_segment')['sales'].sum().reset_index()
        fig_seg = px.bar(seg_sales, x='customer_segment', y='sales', color='customer_segment', title="Sales by Customer Segment")
        st.plotly_chart(fig_seg, use_container_width=True)

# =========================================================
# 2. หน้า Product Management (ค้นหาและดูรายละเอียดสินค้า)
# =========================================================
elif menu == "📦 Product Management":
    st.title("Product Management")
    st.caption("ค้นหาและดูประสิทธิภาพการขายของสินค้า (จากตาราง DIM_PRODUCT & FACT_SALES)")

    search = st.text_input("ค้นหาชื่อสินค้า (Product Name)")
    cat_filter = st.multiselect(
        "กรองหมวดหมู่สินค้า (Category)",
        sorted(filtered_df['product_category'].unique()),
        default=sorted(filtered_df['product_category'].unique())
    )

    prod_summary = filtered_df.groupby(
        ['product_name', 'product_category', 'product_sub_category', 'product_container']
    ).agg(
        total_sales=('sales', 'sum'),
        total_profit=('profit', 'sum'),
        units_sold=('order_quantity', 'sum'),
        avg_unit_price=('unit_price', 'mean')
    ).reset_index()

    prod_summary = prod_summary[prod_summary['product_category'].isin(cat_filter)]
    if search:
        prod_summary = prod_summary[prod_summary['product_name'].str.contains(search, case=False, na=False)]

    prod_summary = prod_summary.sort_values('total_sales', ascending=False)
    st.dataframe(prod_summary, use_container_width=True, hide_index=True)

# =========================================================
# 3. หน้า Customer Management (ดูข้อมูลลูกค้าและกลุ่มลูกค้า)
# =========================================================
elif menu == "👥 Customer Management":
    st.title("Customer Management")
    st.caption("ดูข้อมูลลูกค้า กลุ่มลูกค้า และยอดซื้อสะสม (จากตาราง DIM_CUSTOMER & FACT_SALES)")

    cust_search = st.text_input("ค้นหาชื่อลูกค้า (Customer Name)")
    cust_summary = filtered_df.groupby(['customer_name', 'customer_segment', 'customer_age'], dropna=False).agg(
        total_orders=('order_id', 'nunique'),
        total_sales=('sales', 'sum'),
        total_profit=('profit', 'sum'),
        units_bought=('order_quantity', 'sum')
    ).reset_index().sort_values('total_sales', ascending=False)

    if cust_search:
        cust_summary = cust_summary[cust_summary['customer_name'].str.contains(cust_search, case=False, na=False)]

    col1, col2 = st.columns(2)
    col1.metric("จำนวนลูกค้าทั้งหมด", f"{cust_summary['customer_name'].nunique():,} ราย")
    col2.metric("ยอดซื้อเฉลี่ยต่อราย", f"${cust_summary['total_sales'].mean():,.2f}" if len(cust_summary) > 0 else "$0")

    st.dataframe(cust_summary, use_container_width=True, hide_index=True)

# =========================================================
# 4. หน้า Sales Management (รายการขายและรายละเอียดคำสั่งซื้อ)
# =========================================================
elif menu == "🧾 Sales Management":
    st.title("Sales Management")
    st.caption("รายการคำสั่งซื้อและรายละเอียดการจัดส่ง (จากตาราง FACT_SALES & DIM_SHIPPING)")

    ship_filter = st.multiselect(
        "วิธีจัดส่ง (Ship Mode)",
        sorted(filtered_df['ship_mode'].unique()),
        default=sorted(filtered_df['ship_mode'].unique())
    )
    sales_table = filtered_df[filtered_df['ship_mode'].isin(ship_filter)][[
        'order_id', 'order_date', 'customer_name', 'product_name',
        'ship_mode', 'order_priority', 'order_quantity', 'discount', 'sales', 'profit'
    ]].sort_values('order_date', ascending=False)

    st.dataframe(sales_table.head(500), use_container_width=True, hide_index=True)
    st.caption("แสดง 500 รายการล่าสุด")

# =========================================================
# 5. หน้า Sales Reports (วิเคราะห์ยอดขายและกำไร)
# =========================================================
elif menu == "📈 Sales Reports":
    st.title("Sales Reports")
    st.caption("วิเคราะห์แนวโน้มยอดขายและกำไรรายปี/รายไตรมาส")

    yearly = filtered_df.groupby('year')[['sales', 'profit', 'order_quantity']].sum().reset_index()
    fig_line = px.line(yearly, x='year', y=['sales', 'profit'], markers=True, title="Sales vs Profit Trend by Year")
    st.plotly_chart(fig_line, use_container_width=True)

    st.subheader("ตารางสรุปตามหมวดหมู่ย่อย (Sub-Category)")
    sub_cat = filtered_df.groupby(['product_category', 'product_sub_category']).agg(
        sales=('sales', 'sum'),
        profit=('profit', 'sum'),
        quantity=('order_quantity', 'sum'),
        avg_discount=('discount', 'mean')
    ).reset_index().sort_values('sales', ascending=False)
    st.dataframe(sub_cat, use_container_width=True, hide_index=True)

# =========================================================
# 6. หน้า Analytics (วิเคราะห์เชิงลึกตามพื้นที่และวิธีจัดส่ง)
# =========================================================
elif menu == "🔍 Analytics":
    st.title("Analytics")
    st.caption("วิเคราะห์เชิงลึกตามพื้นที่ (State/Region) และรูปแบบการจัดส่ง")

    state_summary = filtered_df.groupby(['region', 'state'])[['sales', 'profit']].sum().reset_index().sort_values('sales', ascending=False)
    fig_state = px.bar(
        state_summary.head(15), x='state', y='sales', color='region',
        title="Top 15 States by Sales"
    )
    st.plotly_chart(fig_state, use_container_width=True)

    ship_summary = filtered_df.groupby('ship_mode').agg(
        total_sales=('sales', 'sum'),
        total_profit=('profit', 'sum'),
        avg_shipping_cost=('shipping_cost', 'mean')
    ).reset_index()
    fig_ship = px.bar(ship_summary, x='ship_mode', y='avg_shipping_cost', color='ship_mode', title="Average Shipping Cost by Ship Mode")
    st.plotly_chart(fig_ship, use_container_width=True)