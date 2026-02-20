import streamlit as st
import pandas as pd
import sqlite3
import os
import folium
from streamlit_folium import st_folium

# --- الإعدادات الأساسية ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'aqar_office_pro.db')
GALLERY_DIR = os.path.join(BASE_DIR, 'property_gallery')

if not os.path.exists(GALLERY_DIR): os.makedirs(GALLERY_DIR)

st.set_page_config(page_title="نظام مكتب أبو فيصل المتكامل", layout="wide")

# --- تنسيق للطباعة (إخفاء الأزرار والقوائم عند الطباعة) ---
st.markdown("""
    <style>
    @media print {
        .stButton, .stSidebar, .stSelectbox, .stFileUploader, [data-testid="stHeader"], .stLinkButton {
            display: none !important;
        }
        .main .block-container { padding: 0; }
    }
    </style>
""", unsafe_allow_html=True)

# --- قاعدة البيانات ---
def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS properties 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_name TEXT, owner_phone TEXT, 
                 unit_type TEXT, price REAL, district TEXT, map_link TEXT, details TEXT)''')
    # التأكد من وجود عمود details في حال كانت القاعدة قديمة
    try:
        conn.execute("ALTER TABLE properties ADD COLUMN details TEXT")
    except: pass
    conn.commit()
    conn.close()

def get_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM properties", conn)
    conn.close()
    return df

init_db()

# --- واجهة المستخدم ---
st.title("🏢 نظام مكتب أبو فيصل العقاري")

df = get_data()
owners = sorted(df['owner_name'].unique().tolist()) if not df.empty else []

st.sidebar.header("📑 إدارة العملاء")
menu = ["+ إضافة عرض جديد"] + owners
selected_owner = st.sidebar.selectbox("اختر العميل:", menu)

# --- 1. قسم الإضافة ---
if selected_owner == "+ إضافة عرض جديد":
    with st.form("add_form", clear_on_submit=True):
        st.subheader("➕ تسجيل عرض جديد")
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("اسم العميل")
            phone = st.text_input("رقم الجوال")
            u_type = st.selectbox("نوع العقار", ["شقة", "فلة", "أرض", "عمارة"])
        with c2:
            dist = st.text_input("الحي")
            price = st.number_input("السعر", min_value=0.0)
            details = st.text_area("تفاصيل إضافية")
        
        st.write("📍 اضغط على موقع العقار في الخريطة لتحديده تلقائياً:")
        m = folium.Map(location=[24.7136, 46.6753], zoom_start=11)
        m.add_child(folium.LatLngPopup())
        map_output = st_folium(m, height=300, width=700)
        
        generated_link = ""
        if map_output and map_output['last_clicked']:
            lat, lon = map_output['last_clicked']['lat'], map_output['last_clicked']['lng']
            generated_link = f"https://www.google.com/maps?q={lat},{lon}"
            st.success("✅ تم تحديد الموقع بنجاح!")

        if st.form_submit_button("حفظ العرض"):
            if name and dist:
                conn = sqlite3.connect(DB_PATH)
                conn.execute("INSERT INTO properties (owner_name, owner_phone, unit_type, price, district, map_link, details) VALUES (?,?,?,?,?,?,?)",
                             (name, phone, u_type, price, dist, generated_link, details))
                conn.commit()
                conn.close()
                st.success("تم الحفظ!")
                st.rerun()

# --- 2. عرض البيانات والتحكم ---
else:
    client_df = df[df['owner_name'] == selected_owner]
    st.subheader(f"🏠 عروض العميل: {selected_owner}")
    
    for _, row in client_df.iterrows():
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"### {row['unit_type']} - حي {row['district']}")
                st.write(f"💰 **السعر:** {row['price']:,} ريال | 📞 **الجوال:** {row['owner_phone']}")
                st.info(f"📝 **الوصف:** {row['details']}")
            
            with col2:
                # زر الخريطة
                if row['map_link']:
                    st.link_button("🌍 قوقل ماب", row['map_link'], use_container_width=True)
                
                # إدارة الصور في نافذة منبثقة
                prop_img_dir = os.path.join(GALLERY_DIR, str(row['id']))
                if not os.path.exists(prop_img_dir): os.makedirs(prop_img_dir)
                
                with st.popover("🖼️ إدارة الصور", use_container_width=True):
                    up = st.file_uploader("ارفع صور", accept_multiple_files=True, key=f"u{row['id']}")
                    if up:
                        for f in up:
                            with open(os.path.join(prop_img_dir, f.name), "wb") as im:
                                im.write(f.getbuffer())
                        st.rerun()
                    
                    imgs = os.listdir(prop_img_dir)
                    for img in imgs:
                        st.image(os.path.join(prop_img_dir, img), caption=img)

                # أزرار الحذف والتعديل
                if st.button("🗑️ حذف العرض", key=f"d{row['id']}", use_container_width=True):
                    conn = sqlite3.connect(DB_PATH)
                    conn.execute("DELETE FROM properties WHERE id=?", (row['id'],))
                    conn.commit()
                    conn.close()
                    st.rerun()
                
                st.write("---")
                st.caption("للطباعة اضغط Ctrl+P")