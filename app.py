import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import random
import time

# --- 1. ตั้งค่าหน้าเว็บ (Page Config) ---
st.set_page_config(
    page_title="City Ops Center - Smart City Dashboard",
    page_icon="🏙️",
    layout="wide"
)

# --- 2. ฟังก์ชันจำลองข้อมูล (Mock Data) ---
# เราใช้ st.session_state เพื่อเก็บข้อมูลไว้ไม่ให้หายเวลากดปุ่ม Refresh
if 'data' not in st.session_state:
    # สร้างข้อมูลเริ่มต้น 10 จุด รอบๆ อนุสาวรีย์ชัยฯ กรุงเทพ
    initial_data = []
    base_lat, base_lon = 13.7649, 100.5383
    
    categories = ['ถนนชำรุด', 'ขยะตกค้าง', 'ไฟส่องสว่าง', 'น้ำท่วมขัง']
    statuses = ['รอแก้ไข', 'กำลังดำเนินการ', 'เสร็จสิ้น']
    
    for _ in range(10):
        initial_data.append({
            'lat': base_lat + random.uniform(-0.02, 0.02),
            'lon': base_lon + random.uniform(-0.02, 0.02),
            'category': random.choice(categories),
            'severity': random.choice(['High', 'Medium', 'Low']),
            'status': random.choice(statuses),
            'timestamp': pd.Timestamp.now()
        })
    st.session_state.data = pd.DataFrame(initial_data)

# ฟังก์ชันเพิ่มข้อมูลใหม่ (จำลอง Real-time)
def fetch_new_incident():
    base_lat, base_lon = 13.7649, 100.5383
    new_incident = {
        'lat': base_lat + random.uniform(-0.02, 0.02),
        'lon': base_lon + random.uniform(-0.02, 0.02),
        'category': random.choice(['อุบัติเหตุ', 'จราจรติดขัด']), # เหตุการณ์ด่วน
        'severity': 'High',
        'status': 'รอแก้ไข',
        'timestamp': pd.Timestamp.now()
    }
    # เพิ่มแถวใหม่ลงใน DataFrame
    st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([new_incident])], ignore_index=True)
    st.toast('🚨 ได้รับแจ้งเหตุใหม่!', icon="🔥")

# --- 3. ส่วนแสดงผล Sidebar (ตัวกรอง) ---
st.sidebar.title("🛠️ ควบคุมการแสดงผล")
st.sidebar.markdown("ระบบบริหารจัดการเมือง")

# Filter ประเภทปัญหา
selected_cats = st.sidebar.multiselect(
    "เลือกประเภทปัญหา",
    options=st.session_state.data['category'].unique(),
    default=st.session_state.data['category'].unique()
)

# ปุ่มจำลองข้อมูล Real-time
st.sidebar.markdown("---")
st.sidebar.write("📡 **Simulation**")
if st.sidebar.button("จำลองรับแจ้งเหตุใหม่ (Real-time)"):
    fetch_new_incident()

# กรองข้อมูลตามที่เลือก
df_filtered = st.session_state.data[st.session_state.data['category'].isin(selected_cats)]

# --- 4. ส่วน Dashboard หลัก ---
st.title("🏙️ Smart City Command Center")

# KPI Metrics แถวบนสุด
col1, col2, col3, col4 = st.columns(4)
col1.metric("เรื่องร้องเรียนทั้งหมด", len(st.session_state.data))
col2.metric("รอดำเนินการ", len(st.session_state.data[st.session_state.data['status']=='รอแก้ไข']), delta_color="inverse")
col3.metric("ระดับวิกฤต (High)", len(st.session_state.data[st.session_state.data['severity']=='High']), delta_color="inverse")
col4.metric("แก้ไขเสร็จแล้ว", len(st.session_state.data[st.session_state.data['status']=='เสร็จสิ้น']))

# แบ่งหน้าจอเป็น 2 ส่วน: แผนที่ (ซ้าย) และ กราฟ (ขวา)
row2_col1, row2_col2 = st.columns([2, 1])

with row2_col1:
    st.subheader("🗺️ แผนที่จุดเกิดเหตุ")
    
    # สร้างแผนที่ Folium
    m = folium.Map(location=[13.7649, 100.5383], zoom_start=13)
    
    # วาดจุดลงบนแผนที่
    for index, row in df_filtered.iterrows():
        # กำหนดสีตามความรุนแรง
        color = "red" if row['severity'] == 'High' else "orange" if row['severity'] == 'Medium' else "green"
        
        folium.Marker(
            [row['lat'], row['lon']],
            popup=f"<b>{row['category']}</b><br>สถานะ: {row['status']}",
            tooltip=row['category'],
            icon=folium.Icon(color=color, icon="info-sign")
        ).add_to(m)

    # แสดงแผนที่ใน Streamlit
    st_folium(m, width=None, height=500)

with row2_col2:
    st.subheader("📊 วิเคราะห์ข้อมูล")
    
    # กราฟ 1: จำนวนปัญหาแยกตามประเภท
    st.write("**แยกตามประเภทปัญหา**")
    category_counts = df_filtered['category'].value_counts()
    st.bar_chart(category_counts)
    
    # กราฟ 2: สถานะการดำเนินงาน
    st.write("**สถานะการดำเนินงาน**")
    status_counts = df_filtered['status'].value_counts()
    st.dataframe(status_counts, use_container_width=True)

# ตารางข้อมูลดิบด้านล่าง
with st.expander("ดูข้อมูลรายละเอียด (Raw Data)"):
    st.dataframe(df_filtered.sort_values(by='timestamp', ascending=False))