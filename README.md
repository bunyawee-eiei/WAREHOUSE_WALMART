# WAREHOUSE_WALMART
# 🛒 Walmart Retail Data Warehouse & Analytics Web App

โปรเจกต์วิเคราะห์ข้อมูลการขายของ Walmart (ปี 2012–2015) โดยนำข้อมูลดิบจากไฟล์ Excel (8,399 แถว 25 คอลัมน์) มาออกแบบและสร้างเป็น **Data Warehouse (Star Schema)** ด้วย **DuckDB + dbt** แล้วต่อยอดมาสร้างเป็น **Interactive Web App** ด้วย **Streamlit + Plotly**

## 🌐 Live Demo
คลิกเพื่อใช้งานหน้าเว็บจริงได้ที่นี่:  
👉 [Walmart Retail System (Streamlit Cloud)](https://warehousewalmart-aslaigtzwbeuf8jjgf6p6b.streamlit.app/)

---

## 🛠️ Tech Stack & Tools
- **Data Source:** Walmart Retail Sales Data (`walmart_data.xlsx`)
- **Data Processing:** Python, Pandas
- **Data Warehouse & Transformation:** DuckDB (`walmart_dw.duckdb`), dbt-duckdb (Star Schema)
- **Web Application & Visualization:** Streamlit, Plotly, Custom CSS
- **Deployment:** Git, GitHub, Streamlit Community Cloud

---

## 🏗️ Data Warehouse Structure (Star Schema)
ออกแบบและรันผ่าน `dbt` แบ่งเป็นชั้น Staging และ Warehouse (`main_warehouse`):
- **Fact Table:** `fact_sales` (ยอดขาย, กำไร, ส่วนลด, จำนวนสินค้า, ค่าขนส่ง)
- **Dimension Tables:**
  - `dim_date` (วันที่สั่งซื้อ/จัดส่ง, ปี, ไตรมาส, เดือน)
  - `dim_product` (ชื่อสินค้า, หมวดหมู่, หมวดหมู่ย่อย)
  - `dim_customer` (ชื่อลูกค้า, กลุ่มลูกค้า, อายุ)
  - `dim_location` (เมือง, รัฐ, ภูมิภาค)
  - `dim_shipping` (รูปแบบการจัดส่ง, ความสำคัญของออเดอร์)

---

## 📱 ฟีเจอร์ใน Web App (7 หน้า)
1. **Dashboard** — ภาพรวมยอดขาย กำไร และสัดส่วนตามหมวดหมู่/ภูมิภาค
2. **Product Management** — ค้นหาและดูประสิทธิภาพสินค้า
3. **Customer Management** — ดูข้อมูลและยอดซื้อสะสมของลูกค้า
4. **Sales Management** — รายการคำสั่งซื้อและรายละเอียดการขาย
5. **Shipping Management** — วิเคราะห์ระยะเวลาและค่าใช้จ่ายในการจัดส่ง
6. **Data Analytics** — วิเคราะห์เชิงลึกตามส่วนลด รัฐ และรูปแบบการจัดส่ง
7. **Reports** — รายงานสรุปผลประกอบการ พร้อมปุ่ม **Export CSV**

---

## 💻 วิธีรันในเครื่อง (Local Setup)
```bash
# 1. ติดตั้งไลบรารีที่จำเป็น
pip install -r requirements.txt

# 2. รันหน้าเว็บ Streamlit
streamlit run app.py
