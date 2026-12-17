import pandas as pd
import duckdb

print("1. กำลังอ่านไฟล์ walmart_data.xlsx ...")
df = pd.read_excel('walmart_data.xlsx', sheet_name='walmart Retail Data')

# แปลงชื่อคอลัมน์เป็นตัวพิมพ์เล็กและแทนที่ช่องว่างด้วย _ (เพื่อเขียน SQL ใน dbt ได้ง่าย)
df.columns = [
    c.strip().lower().replace(' ', '_').replace('-', '_')
    for c in df.columns
]

print("2. กำลังสร้างฐานข้อมูล walmart_dw.duckdb และโหลดข้อมูลเข้า schema raw ...")
con = duckdb.connect('walmart_dw.duckdb')
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
con.execute("CREATE OR REPLACE TABLE raw.walmart_retail_data AS SELECT * FROM df")

# ตรวจสอบจำนวนแถว
row_count = con.execute("SELECT COUNT(*) FROM raw.walmart_retail_data").fetchone()[0]
con.close()

print(f"✅ โหลดข้อมูลสำเร็จ! ตาราง raw.walmart_retail_data มีทั้งหมด {row_count:,} แถว")