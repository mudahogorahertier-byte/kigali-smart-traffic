import streamlit as st
import folium
from streamlit_folium import st_folium
import geopandas as gpd
import json

# 1. PAGE CONFIGURATION WITH PREMIUM SMART CITY FEEL
st.set_page_config(
    page_title="Kigali Smart Traffic OS", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# ADVANCED UI/UX DESIGN (SKY BLUE & NEON GREEN HIGH CONTRAST)
# ==========================================
st.markdown("""
    <style>
    @import url('https://googleapis.com');
    
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
        background-color: #f0fdf4; 
    }
    
    /* Sidebar Design */
    [data-testid="stSidebar"] {
        background-color: #0c4a6e !important; 
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p, 
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] label {
        color: #e0f2fe !important; 
    }
    
    /* Tabs Design */
    .stTabs [data-baseweb="tab-list"] {
        gap: 15px;
        background-color: #ffffff;
        padding: 10px;
        border-radius: 10px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #f0fdf4;
        border-radius: 8px;
        color: #0369a1; 
        font-weight: 600;
        padding: 10px 20px;
        transition: all 0.3s ease;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0284c7 !important; 
        color: white !important;
    }
    
    /* Buttons Design */
    div.stButton > button:first-child {
        background-color: #0284c7;
        color: white;
        border-radius: 8px;
        font-weight: 600;
        border: none;
        padding: 10px 20px;
        width: 100%;
        transition: all 0.3s ease;
    }
    div.stButton > button:first-child:hover {
        background-color: #0369a1;
        transform: translateY(-2px);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# DATA LOADING & INITIALIZATION
# ==========================================
if 'traffic_updates' not in st.session_state:
    st.session_state.traffic_updates = {}
if 'show_user_location' not in st.session_state:
    st.session_state.show_user_location = False

@st.cache_data
def load_base_data():
    gdf_roads = gpd.read_file("roads.geojson")
    with open("services.json", "r") as f:
        services_data = json.load(f)
    # Gukuramo Sofia camera live nk'uko wabisabye bwa mbere
    services_filtered = [s for s in services_data if s["name"] != "Sofia Speed Camera"]
    return gdf_roads, services_filtered

gdf, services = load_base_data()

# Guhuza amakuru ava kuri Control Panel ya Leta (Dynamic Sync)
for idx, row in gdf.iterrows():
    road_id = row['id'] if 'id' in gdf.columns else row['muhanda']
    if road_id in st.session_state.traffic_updates:
        gdf.at[idx, 'status'] = st.session_state.traffic_updates[road_id]['status']
        gdf.at[idx, 'color'] = st.session_state.traffic_updates[road_id]['color']
        gdf.at[idx, 'speed'] = st.session_state.traffic_updates[road_id]['speed']

# ==========================================
# NAVIGATION TABS
# ==========================================
tab1, tab2 = st.tabs(["⚡ NAVIGATION CENTER (DRIVER)", "👮 CONTROL CENTER (RNP / CITY OFFICE)"])

# ------------------------------------------
# TAB 1: URUBUGA RW'UMUSHOFERI (USER SIDE)
# ------------------------------------------
with tab1:
    st.markdown("""
        <div style="background: linear-gradient(135deg, #0284c7 0%, #38bdf8 100%); padding: 30px; border-radius: 15px; color: white; margin-bottom: 25px; box-shadow: 0 4px 15px rgba(56, 189, 248, 0.3);">
            <h1 style='margin:0; font-size: 2.5rem; font-weight: 700;'>🚗 Kigali Smart Traffic</h1>
            <p style='margin:5px 0 0 0; opacity: 0.9; font-size: 1.1rem;'>Dynamic Routing, Real-Time Geo-Mapping & SOS Emergency Dispatch System</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    user_lat, user_lon = -1.9442, 30.0602 # Coordinates z'aho umushoferi ari (Default User Location)
    
    with col1:
        st.sidebar.markdown("<h2 style='text-align: center; font-weight: 700; color: #38bdf8;'>🎮 CONTROLS</h2>", unsafe_allow_html=True)
        origin = st.sidebar.text_input("📍 1. Aho uvuye (Origin):", "Remera / Giporoso", key="origin_input")
        destination = st.sidebar.text_input("🏁 2. Aho ugiye (Destination):", "Nyarugenge", key="dest_input")
        
        c1, c2 = st.sidebar.columns(2)
        check_traffic = c1.button("📊 3. Reba Ambutiyage")
        
        # 4. REBA AHO UHEREREYE (Location Action Clicked)
        if c2.button("📍 4. Reba Aho Uri"):
            st.session_state.show_user_location = True
            st.sidebar.markdown(f"""
                <div style='background-color:#0c4a6e; padding:12px; border-radius:8px; border-left:4px solid #4ade80; margin-top:10px;'>
                    <p style='margin:0; font-size:0.9rem; font-weight:bold; color:#4ade80;'>🧭 CURRENT COORDINATES</p>
                    <p style='margin:5px 0 0 0; font-size:0.85rem; font-family:monospace; color:#e0f2fe;'>Lat: {user_lat}<br>Lon: {user_lon}</p>
                </div>
            """, unsafe_allow_html=True)
            
        st.sidebar.markdown("---")
        st.sidebar.markdown("<p style='margin-bottom:5px; font-weight:bold;'>🚨 EMERGENCY ASSISTANCE</p>", unsafe_allow_html=True)
        st.sidebar.markdown(
            '<a href="tel:0788311115" style="display: block; padding: 12px; background-color: #ef4444; color: white; text-align: center; border-radius: 8px; text-decoration: none; font-weight: bold; box-shadow: 0 4px 6px -1px rgba(239, 68, 68, 0.4);">📞 Call RNP: 0788 311 115</a>', 
            unsafe_allow_html=True
        )
        
        # SHARE LOCATION (SOS System)
        st.sidebar.markdown("---")
        st.sidebar.markdown("<p style='margin-bottom:5px; font-weight:bold;'>🔗 SOS SHARE LOCATION</p>", unsafe_allow_html=True)
        share_url = f"https://google.com{user_lat},{user_lon}"
        if st.sidebar.button("💬 Share SOS via WhatsApp"):
            st.sidebar.success("🔗 SOS Link generated successfully!")
            st.sidebar.code(share_url, language="text")
            
        # IBYO WARI WIBAGIWE: Crowdsourcing Reports
        st.sidebar.markdown("---")
        st.sidebar.markdown("<p style='margin-bottom:5px; font-weight:bold;'>📢 CROWDSOURCED REPORTS</p>", unsafe_allow_html=True)
        report_type = st.sidebar.selectbox("Select Road Incident:", ["Accident / Impanuka", "Heavy Rain / Imvura", "Road Maintenance"])
        if st.sidebar.button("Submit Report to Police"):
            st.sidebar.success("✅ Incident logged. Thank you!")
            
        st.sidebar.subheader("🎙️ Voice & Premium Controls")
        voice_on = st.sidebar.checkbox("🔊 Activates Voice Navigation (Kinyarwanda)")
        lane_alert = st.sidebar.checkbox("🚌 Kumenyesha imihanda ya Bisi (Bus lanes)")
        
        # Premium MoMo Payment Agasanduku
        st.sidebar.markdown("---")
        st.sidebar.subheader("👑 MoMo Subscription")
        phone = st.sidebar.text_input("Numero ya MoMo:", "0788XXXXXX")
        if st.sidebar.button("Gura Premium (1,000 RWF)"):
            st.sidebar.success("💸 Ubwishyu bwatangijwe!")

    # Dynamic Center Map Logic
    center_lat = user_lat if st.session_state.show_user_location else -1.9592
    center_lon = user_lon if st.session_state.show_user_location else 30.1035
    kigali_map = folium.Map(location=[center_lat, center_lon], zoom_start=14, tiles="Cartodb Positron")

    # DRAW ROAD LAYER WITH COLOR CORRECTION (Umutuku vs Icyatsi Kibonerana)
    for _, row in gdf.iterrows():
        is_alt = row.get('type') == 'alternative'
        if is_alt:
            # Inzira y'ubusamo itwika umurengo ucagaguye w'ubururu bw'ikirere (Dashed Sky Blue)
            line_style = {'color': '#0284c7', 'weight': 6, 'opacity': 0.9, 'dashArray': '8, 8'}
        else:
            # GUKOSORA IBARA: Niba umuhanda muri storage ari green, hano utwika icyatsi kibonerana (Neon Green #22c55e)
            road_color = '#22c55e' if row['color'] == 'green' else row['color']
            line_style = {'color': road_color, 'weight': 7, 'opacity': 0.8}
            
        sim_geo = folium.GeoJson(
            row['geometry'].__geo_interface__,
            style_function=lambda x, style=line_style: style
        )
        sim_geo.add_child(folium.Popup(f"<b>{row['muhanda']}</b><br>Speed: {row['speed']}<br>Status: {row['status']}"))
        sim_geo.add_to(kigali_map)

    # Draw Services (Hospitals/Garages)
    for s in services:
        folium.Marker(
            location=[s["lat"], s["lon"]],
            popup=s["name"],
            icon=folium.Icon(icon=s["icon"], color=s["color"], prefix='fa')
        ).add_to(kigali_map)

    # User Marker Location
    if st.session_state.show_user_location:
        folium.Marker(
            location=[user_lat, user_lon],
            popup=f"Uri Hano (Lat: {user_lat}, Lon: {user_lon})",
            icon=folium.Icon(icon="info-sign", color="darkblue")
        ).add_to(kigali_map)

    # Render Screen Views
    with col1:
        st.subheader("🗺️ LIVE SYSTEM GEOSPATIAL MAP")
        st_folium(kigali_map, width=850, height=520, key="driver_map_v7")
        
        # Kugaragaza GPS coordinate hano hasi muri screen ya map
        if st.session_state.show_user_location:
            st.metric(label="🧭 Live Coordinates on Screen Analytics", value=f"Lat: {user_lat} | Lon: {user_lon}")

    with col2:
        st.subheader("📋 NETWORK TRAFFIC FLOW")
        
        if lane_alert:
            st.markdown("<div style='background-color: #fffbeb; border: 1px solid #f59e0b; padding: 10px; border-radius: 6px; margin-bottom: 15px;'><small style='color: #b45309; font-weight: bold;'>🚌 BUS-LANE ACTIVE</small></div>", unsafe_allow_html=True)

        for _, row in gdf.iterrows():
            if row.get('type') == 'alternative':
                st.markdown(f"""
                    <div style='background-color: #e0f2fe; border-left: 6px solid #0284c7; padding: 15px; border-radius: 8px; margin-bottom: 10px;'>
                        <strong style='color:#0369a1;'>🔄 ALTERNATIVE ROUTE (Sky Blue Dashed Line)</strong><br>
                        <span style='font-size:0.95rem; color:#0f172a;'>{row['muhanda']}</span><br>
                        <span style='background-color:#0284c7; color:white; padding:2px 6px; border-radius:4px; font-size:0.8rem; font-weight:bold;'>Speed: {row['speed']} ({row['status']})</span>
                    </div>
                """, unsafe_allow_html=True)
            else:
                card_bg = "#fef2f2" if row['color'] == 'red' else "#e1fbec" # Neon Green Background Card
                border_c = "#ef4444" if row['color'] == 'red' else "#4ade80" # Neon Green Border
                text_c = "#991b1b" if row['color'] == 'red' else "#14532d"
                label_txt = "🛑 MAIN ARTERIAL ROAD (CONGESTED - RED)" if row['color'] == 'red' else "✨ MAIN ARTERIAL ROAD (CLEAR - NEON GREEN)"
                
                st.markdown(f"""
                    <div style='background-color: {card_bg}; border-left: 6px solid {border_c}; padding: 15px; border-radius: 8px; margin-bottom: 10px; color: {text_c};'>
                        <strong>{label_txt}</strong><br>
                        <span style='font-size:0.95rem; color:#0f172a;'>{row['muhanda']}</span><br>
                        <span style='background-color:{border_c}; color:{text_c}; padding:2px 6px; border-radius:4px; font-size:0.8rem; font-weight:bold;'>Speed: {row['speed']} ({row['status']})</span>
                    </div>
                """, unsafe_allow_html=True)
        if voice_on:
            st.caption("🔊 'Inzira y'ubusamo ya Kabeza ni nyabagendwa, koresha ubururu bw'ikirere.'")

# ------------------------------------------
# TAB 2: POLICE ADMINISTRATIVE INTERFACE (IFITE PASSWORD)
# ------------------------------------------
with tab2:
    st.markdown("""
        <div style="background: linear-gradient(135deg, #0c4a6e 0%, #0284c7 100%); padding: 25px; border-radius: 12px; color: white; margin-bottom: 20px;">
            <h2 style='margin:0; font-weight: 700; color: #f8fafc;'>🏛️ Command & Control Dashboard</h2>
            <p style='margin:5px 0 0 0; opacity: 0.8;'>Restricted Access Area for City of Kigali & RNP Traffic Operations</p>
        </div>
    """, unsafe_allow_html=True)
    
    password_input = st.text_input("🔐 Please Authenticate (Enter Security Key):", type="password", key="admin_password")
    
    if password_input == "RWANDA@TRAFFIC":
        st.success("🔓 Access Granted. Network live injection system online.")
        st.markdown("---")
        
        col_adm1, col_adm2 = st.columns(2)
        
        with col_adm1:
            st.subheader("⚡ Traffic Override Panel")
            road_options = {row['id'] if 'id' in gdf.columns else row['muhanda']: row['muhanda'] for _, row in gdf.iterrows()}
            selected_road_id = st.selectbox("Select Target Road Network:", list(road_options.keys()), format_func=lambda x: road_options[x], key="admin_select")
            
            new_status = st.selectbox("Update Level of Service (LOS):", ["Clear (Icyatsi)", "Moderate (Umondo)", "Heavy Traffic (Umutuku)", "Umuhanda Wafunzwe (Blocked)"], key="status_select")
            new_speed = st.text_input("Current Segment Speed:", "5 km/h", key="speed_input")
            
            color_map = {"Clear (Icyatsi)": "green", "Moderate (Umondo)": "orange", "Heavy Traffic (Umutuku)": "red", "Umuhanda Wafunzwe (Blocked)": "black"}
            new_color = color_map[new_status]
            
            if st.button("🔴 Push Live Update to City Network", key="admin_submit"):
                st.session_state.traffic_updates[selected_road_id] = {
                    "status": new_status,
                    "color": new_color,
                    "speed": new_speed
                }
                st.balloons()
                st.success("🛰️ Database updated. Traffic state broadcasting to all drivers.")
                
        with col_adm2:
            st.subheader("📈 City Congestion Heatmap Analytics")
            st.info("ℹ️ System is running optimal. Geospatial servers are operating normally (EPSG:4326 Datum).")
            
            # GUKOSORA IKOSA RYA NYUMA: Inkingi eshatu z'amakuru (Fixed metrics placement)
            col_m1, col_m2, col_m3 = st.columns(3)
            col_m1.metric(label="Active Network Drivers", value="1,240")
            col_m2.metric(label="Average City Delay", value="4.2 Mins", delta="-1.5 Mins")
            col_m3.metric(label="SOS Dispatch Ready", value="12 Teams")
            
    elif password_input != "":
        st.error("🛑 Security Breach: Unauthorized Access Detected. Incorrect Security Key.")
