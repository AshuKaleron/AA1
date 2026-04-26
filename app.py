import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime

# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="PropIntel AI — Indian Property Price Intelligence",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# FUTURISTIC CSS (Glassmorphism + HUD)
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=JetBrains+Mono:wght@400;600&family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"]  {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(1200px 800px at 10% -10%, rgba(99,102,241,0.18), transparent),
        radial-gradient(1000px 700px at 110% 10%, rgba(236,72,153,0.12), transparent),
        radial-gradient(900px 700px at 50% 120%, rgba(34,211,238,0.12), transparent),
        linear-gradient(180deg, #05060d 0%, #0a0b17 60%, #05060d 100%);
    color: #e6e8ef;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
    background-size: 40px 40px;
    mask-image: radial-gradient(ellipse at center, black 40%, transparent 85%);
    z-index: 0;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 4rem;
    position: relative;
    z-index: 1;
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    letter-spacing: 0.5px;
}

.hero {
    padding: 28px 32px;
    border-radius: 22px;
    background: linear-gradient(135deg, rgba(99,102,241,0.22), rgba(236,72,153,0.12) 60%, rgba(34,211,238,0.18));
    border: 1px solid rgba(255,255,255,0.10);
    backdrop-filter: blur(14px);
    box-shadow: 0 20px 60px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.06);
    margin-bottom: 18px;
}
.hero h1 {
    margin: 0;
    font-size: 2.2rem;
    background: linear-gradient(90deg, #c7d2fe, #67e8f9 40%, #f0abfc);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.hero p { margin: 6px 0 0; color: #b7bdd0; font-size: 0.95rem; }

.metric-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 18px;
    padding: 16px 18px;
    backdrop-filter: blur(10px);
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
    transition: transform .2s ease, border .2s ease;
}
.metric-card:hover {
    transform: translateY(-2px);
    border-color: rgba(124,237,255,0.35);
}
.metric-card .label {
    text-transform: uppercase;
    letter-spacing: 1.2px;
    font-size: .72rem;
    color: #93a1c4;
    font-family: 'JetBrains Mono', monospace;
}
.metric-card .value {
    font-family: 'Orbitron', sans-serif;
    font-size: 1.6rem;
    color: #e9ecf8;
    margin-top: 6px;
}
.metric-card .delta { font-size: .78rem; color: #7dd3fc; margin-top: 2px; }

.glass-panel {
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 18px 20px;
    backdrop-filter: blur(10px);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
}

.chip {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: .72rem;
    font-family: 'JetBrains Mono', monospace;
    background: rgba(34,211,238,0.10);
    border: 1px solid rgba(34,211,238,0.35);
    color: #a5f3fc;
    margin-right: 6px;
}
.chip.pink { background: rgba(236,72,153,0.10); border-color: rgba(236,72,153,0.35); color: #fbcfe8; }
.chip.amber { background: rgba(245,158,11,0.10); border-color: rgba(245,158,11,0.40); color: #fde68a; }
.chip.green { background: rgba(16,185,129,0.10); border-color: rgba(16,185,129,0.40); color: #a7f3d0; }

hr {
    border: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.18), transparent);
    margin: 16px 0;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(10,11,23,0.92), rgba(10,11,23,0.85));
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] * { color: #cfd4e6 !important; }

.stButton>button, .stDownloadButton>button {
    background: linear-gradient(135deg, #6366f1, #ec4899);
    color: white;
    border: 0;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 600;
    letter-spacing: .4px;
    box-shadow: 0 10px 28px rgba(99,102,241,0.35);
    transition: transform .2s;
}
.stButton>button:hover, .stDownloadButton>button:hover { transform: translateY(-1px); }

.stTabs [data-baseweb="tab-list"] { gap: 6px; }
.stTabs [data-baseweb="tab"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px 12px 0 0;
    color: #cbd5e1;
    padding: 10px 18px;
    font-family: 'JetBrains Mono', monospace;
    font-size: .85rem;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(99,102,241,0.25), rgba(236,72,153,0.18));
    color: #ffffff;
    border-color: rgba(255,255,255,0.18);
}

div[data-baseweb="select"] > div, .stNumberInput input, .stTextInput input {
    background: rgba(255,255,255,0.04) !important;
    color: #e6e8ef !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
}

.prediction-banner {
    padding: 28px;
    border-radius: 22px;
    text-align: center;
    background: linear-gradient(120deg, rgba(16,185,129,0.28), rgba(34,211,238,0.24) 55%, rgba(99,102,241,0.28));
    border: 1px solid rgba(167,243,208,0.35);
    box-shadow: 0 20px 60px rgba(16,185,129,0.2);
}
.prediction-banner .label {
    font-family: 'JetBrains Mono', monospace;
    color: #a7f3d0;
    letter-spacing: 2px;
    font-size: .82rem;
}
.prediction-banner .price {
    font-family: 'Orbitron', sans-serif;
    font-size: 3rem;
    font-weight: 900;
    color: #ffffff;
    text-shadow: 0 0 24px rgba(52,211,153,0.45);
}
.prediction-banner .range { color: #cbd5e1; font-family: 'JetBrains Mono', monospace; }

.asset-card {
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 18px;
    padding: 18px 20px;
    backdrop-filter: blur(10px);
    height: 100%;
}
.asset-title {
    font-family: 'Orbitron', sans-serif;
    font-size: 1.05rem;
    color: #e6e8ef;
    margin-bottom: 10px;
    letter-spacing: 1px;
}
.kv {
    display: flex;
    justify-content: space-between;
    padding: 4px 0;
    border-bottom: 1px dashed rgba(255,255,255,0.06);
    font-family: 'JetBrains Mono', monospace;
    font-size: .82rem;
}
.kv .k { color: #94a3b8; }
.kv .v { color: #e2e8f0; }

footer {visibility: hidden;}
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# LOAD ARTIFACTS
# ---------------------------------------------------------------------------
ARTIFACT_DIR = "outputs/step9"
if not os.path.isdir(ARTIFACT_DIR):
    for _candidate in ("./outputs/step9", "../outputs/step9", "step9"):
        if os.path.isdir(_candidate):
            ARTIFACT_DIR = _candidate
            break

@st.cache_resource(show_spinner=False)
def load_artifacts():
    model = joblib.load(f"{ARTIFACT_DIR}/best_model.pkl")
    model_name = joblib.load(f"{ARTIFACT_DIR}/best_model_name.pkl")
    scaler = joblib.load(f"{ARTIFACT_DIR}/standard_scaler.pkl")
    label_encoders = joblib.load(f"{ARTIFACT_DIR}/label_encoders.pkl")
    city_encoder = joblib.load(f"{ARTIFACT_DIR}/city_encoder.pkl")
    feature_columns = joblib.load(f"{ARTIFACT_DIR}/feature_columns.pkl")
    clustering_model = joblib.load(f"{ARTIFACT_DIR}/best_clustering_model.pkl")
    cluster_scaler = joblib.load(f"{ARTIFACT_DIR}/cluster_scaler.pkl")
    transform_log = pd.read_csv(f"{ARTIFACT_DIR}/transform_log.csv")
    try:
        model_comparison = pd.read_csv(f"{ARTIFACT_DIR}/model_comparison.csv")
    except Exception:
        model_comparison = None
    try:
        cv_results = pd.read_csv(f"{ARTIFACT_DIR}/cv_results.csv")
    except Exception:
        cv_results = None
    return (model, model_name, scaler, label_encoders, city_encoder,
            feature_columns, clustering_model, cluster_scaler,
            transform_log, model_comparison, cv_results)

(model, model_name, scaler, label_encoders, city_encoder,
 feature_columns, clustering_model, cluster_scaler,
 transform_log, model_comparison, cv_results) = load_artifacts()

# ---------------------------------------------------------------------------
# CITY COORDINATES (90 Indian cities)
# ---------------------------------------------------------------------------
CITY_COORDS = {
    "Mumbai": (19.0760, 72.8777), "Delhi": (28.7041, 77.1025),
    "Bangalore": (12.9716, 77.5946), "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707), "Kolkata": (22.5726, 88.3639),
    "Pune": (18.5204, 73.8567), "Ahmedabad": (23.0225, 72.5714),
    "Surat": (21.1702, 72.8311), "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462), "Kanpur": (26.4499, 80.3319),
    "Nagpur": (21.1458, 79.0882), "Indore": (22.7196, 75.8577),
    "Thane": (19.2183, 72.9781), "Bhopal": (23.2599, 77.4126),
    "Visakhapatnam": (17.6868, 83.2185), "Patna": (25.5941, 85.1376),
    "Vadodara": (22.3072, 73.1812), "Ghaziabad": (28.6692, 77.4538),
    "Ludhiana": (30.9010, 75.8573), "Agra": (27.1767, 78.0081),
    "Nashik": (19.9975, 73.7898), "Faridabad": (28.4089, 77.3178),
    "Meerut": (28.9845, 77.7064), "Rajkot": (22.3039, 70.8022),
    "Varanasi": (25.3176, 82.9739), "Srinagar": (34.0837, 74.7973),
    "Aurangabad": (19.8762, 75.3433), "Dhanbad": (23.7957, 86.4304),
    "Amritsar": (31.6340, 74.8723), "Navi Mumbai": (19.0330, 73.0297),
    "Allahabad": (25.4358, 81.8463), "Prayagraj": (25.4358, 81.8463),
    "Ranchi": (23.3441, 85.3096), "Howrah": (22.5958, 88.2636),
    "Coimbatore": (11.0168, 76.9558), "Jabalpur": (23.1815, 79.9864),
    "Gwalior": (26.2183, 78.1828), "Vijayawada": (16.5062, 80.6480),
    "Jodhpur": (26.2389, 73.0243), "Madurai": (9.9252, 78.1198),
    "Raipur": (21.2514, 81.6296), "Kota": (25.2138, 75.8648),
    "Chandigarh": (30.7333, 76.7794), "Guwahati": (26.1445, 91.7362),
    "Solapur": (17.6599, 75.9064), "Hubli": (15.3647, 75.1240),
    "Mysore": (12.2958, 76.6394), "Tiruchirappalli": (10.7905, 78.7047),
    "Bareilly": (28.3670, 79.4304), "Aligarh": (27.8974, 78.0880),
    "Tiruppur": (11.1085, 77.3411), "Gurgaon": (28.4595, 77.0266),
    "Gurugram": (28.4595, 77.0266), "Moradabad": (28.8386, 78.7733),
    "Jalandhar": (31.3260, 75.5762), "Bhubaneswar": (20.2961, 85.8245),
    "Salem": (11.6643, 78.1460), "Warangal": (17.9689, 79.5941),
    "Mira-Bhayandar": (19.2952, 72.8544), "Thiruvananthapuram": (8.5241, 76.9366),
    "Bhiwandi": (19.2813, 73.0483), "Saharanpur": (29.9680, 77.5552),
    "Guntur": (16.3067, 80.4365), "Amravati": (20.9374, 77.7796),
    "Bikaner": (28.0229, 73.3119), "Noida": (28.5355, 77.3910),
    "Greater Noida": (28.4744, 77.5040), "Jamshedpur": (22.8046, 86.2029),
    "Bhilai": (21.1938, 81.3509), "Cuttack": (20.4625, 85.8828),
    "Firozabad": (27.1591, 78.3957), "Kochi": (9.9312, 76.2673),
    "Nellore": (14.4426, 79.9865), "Bhavnagar": (21.7645, 72.1519),
    "Dehradun": (30.3165, 78.0322), "Durgapur": (23.5204, 87.3119),
    "Asansol": (23.6739, 86.9524), "Rourkela": (22.2604, 84.8536),
    "Nanded": (19.1383, 77.3210), "Kolhapur": (16.7050, 74.2433),
    "Ajmer": (26.4499, 74.6399), "Gulbarga": (17.3297, 76.8343),
    "Jamnagar": (22.4707, 70.0577), "Ujjain": (23.1765, 75.7885),
    "Siliguri": (26.7271, 88.3953), "Jhansi": (25.4484, 78.5685),
    "Sangli": (16.8524, 74.5815), "Mangalore": (12.9141, 74.8560),
    "Erode": (11.3410, 77.7172), "Belgaum": (15.8497, 74.4977),
    "Tirunelveli": (8.7139, 77.7567), "Malegaon": (20.5579, 74.5089),
    "Gaya": (24.7914, 85.0002), "Udaipur": (24.5854, 73.7125),
    "Panaji": (15.4909, 73.8278), "Shimla": (31.1048, 77.1734)
}

# ---------------------------------------------------------------------------
# INFERENCE LOGIC (byte-identical to notebook pipeline)
# ---------------------------------------------------------------------------
def build_final_row(seller_type, bhk_type, bhk_no, sqft,
                     parking, furnishing, lift,
                     city_name, latitude, longitude):
    row = {}
    row['seller_type'] = seller_type
    row['bhk_type'] = bhk_type
    row['parking'] = parking
    row['furnishing'] = furnishing
    row['lift'] = lift
    row['bhk_or_rk'] = bhk_type

    row['bhk_no.'] = float(bhk_no)
    row['square_feet'] = float(sqft)
    row['latitude'] = float(latitude)
    row['longitude'] = float(longitude)
    row['log_square_feet'] = np.log1p(float(sqft))
    row['price_per_sqft'] = 0.0

    df_row = pd.DataFrame([row])

    for col, le in label_encoders.items():
        if col in df_row.columns:
            val = df_row[col].iloc[0]
            classes = list(le.classes_)
            if val not in classes:
                val = classes[0]
            df_row[col] = le.transform([val])

    if city_name in city_encoder.city_means:
        df_row['city_encoded'] = city_encoder.city_means[city_name]
    else:
        df_row['city_encoded'] = city_encoder.global_mean

    for col in feature_columns:
        if col not in df_row.columns:
            df_row[col] = 0.0

    df_row = df_row[feature_columns]
    return df_row

def run_prediction(seller_type, bhk_type, bhk_no, sqft,
                   parking, furnishing, lift,
                   city_name, latitude, longitude, n_noise=7):
    df_row = build_final_row(seller_type, bhk_type, bhk_no, sqft,
                              parking, furnishing, lift,
                              city_name, latitude, longitude)
    scaled = pd.DataFrame(scaler.transform(df_row), columns=feature_columns)
    log_pred = model.predict(scaled)[0]
    pred = float(np.expm1(log_pred))

    noisy = []
    for _ in range(n_noise):
        pert = df_row.copy()
        pert['square_feet'] = pert['square_feet'] * np.random.uniform(0.97, 1.03)
        pert['log_square_feet'] = np.log1p(pert['square_feet'])
        pert['latitude'] = pert['latitude'] + np.random.uniform(-0.01, 0.01)
        pert['longitude'] = pert['longitude'] + np.random.uniform(-0.01, 0.01)
        s = pd.DataFrame(scaler.transform(pert), columns=feature_columns)
        noisy.append(float(np.expm1(model.predict(s)[0])))
    sigma = float(np.std(noisy))
    return pred, sigma, df_row

def run_clustering(df_row):
    try:
        cluster_input = df_row[['latitude','longitude','square_feet']].copy()
        try:
            cluster_scaled = cluster_scaler.transform(cluster_input)
        except Exception:
            cluster_scaled = cluster_scaler.transform(cluster_input.values)
        if hasattr(clustering_model, 'predict'):
            cluster_id = int(clustering_model.predict(cluster_scaled)[0])
        else:
            cluster_id = -1
    except Exception:
        cluster_id = -1
    return cluster_id

def inr_format(x):
    if x >= 1e7:   return f"₹{x/1e7:.2f} Cr"
    if x >= 1e5:   return f"₹{x/1e5:.2f} L"
    return f"₹{x:,.0f}"

# ---------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------------------------
st.sidebar.markdown("""
<div style='padding:14px 8px 18px 8px; text-align:center;'>
  <div style='font-family:Orbitron; font-size:1.15rem;
              background:linear-gradient(90deg,#60a5fa,#f472b6);
              -webkit-background-clip:text; color:transparent;'>PROPINTEL AI</div>
  <div style='font-family:JetBrains Mono; font-size:.72rem; color:#94a3b8; letter-spacing:2px;'>
    v2.0 • NEURAL VALUATION
  </div>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "NAVIGATION",
    ["Valuation Engine", "Compare Assets", "Market Intelligence", "Model Lab", "About"],
    label_visibility="collapsed"
)

st.sidebar.markdown("<hr>", unsafe_allow_html=True)
st.sidebar.markdown(f"""
<div class='metric-card'>
    <div class='label'>DEPLOYED MODEL</div>
    <div class='value' style='font-size:1.05rem;'>{model_name}</div>
    <div class='delta'>{len(feature_columns)} features • production</div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown(f"""
<div class='metric-card' style='margin-top:10px;'>
    <div class='label'>SYSTEM TIME</div>
    <div class='value' style='font-size:1.05rem;'>{datetime.now().strftime('%H:%M:%S')}</div>
    <div class='delta'>{datetime.now().strftime('%d %b %Y')}</div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# HERO
# ---------------------------------------------------------------------------
st.markdown(f"""
<div class='hero'>
  <h1>PropIntel AI — Indian Property Price Intelligence</h1>
  <p>End-to-end neural valuation engine — powered by <b>{model_name}</b> •
  <span class='chip'>12-model benchmark</span>
  <span class='chip pink'>Cross-validated</span>
  <span class='chip green'>Bayes-tuned</span>
  <span class='chip amber'>Production artifacts</span></p>
</div>
""", unsafe_allow_html=True)

# ===========================================================================
#  PAGE 1 — VALUATION ENGINE
# ===========================================================================
if page == "Valuation Engine":

    col_left, col_right = st.columns([1.05, 1], gap="large")

    with col_left:
        st.markdown("### ⚙️ Property Configuration")

        tabs = st.tabs(["🏠 Property", "📍 Location", "📋 Compliance"])

        with tabs[0]:
            c1, c2 = st.columns(2)
            with c1:
                seller_type = st.selectbox("Seller Type", ["Owner", "Agent", "Builder"])
                bhk_type = st.selectbox("Layout", ["BHK", "RK"])
                bhk_no = st.slider("Bedrooms (BHK)", 1, 10, 2)
            with c2:
                sqft = st.number_input("Built-up Area (sqft)", 100, 20000, 1000, step=50)
                furnishing = st.selectbox("Furnishing", ["Unfurnished", "Semi-Furnished", "Furnished"])

        with tabs[1]:
            city_list = sorted(CITY_COORDS.keys())
            default_city = city_list.index("Bangalore") if "Bangalore" in city_list else 0
            city_name = st.selectbox("City", city_list, index=default_city, key="val_city")
            default_lat, default_lon = CITY_COORDS[city_name]
            c3, c4 = st.columns(2)
            with c3:
                latitude = st.number_input("Latitude",  value=float(default_lat),
                                           format="%.6f", key=f"val_lat_{city_name}")
            with c4:
                longitude = st.number_input("Longitude", value=float(default_lon),
                                            format="%.6f", key=f"val_lon_{city_name}")
            mini_df = pd.DataFrame({'lat':[latitude], 'lon':[longitude], 'city':[city_name]})
            mini_map = px.scatter_mapbox(mini_df, lat='lat', lon='lon', hover_name='city',
                                         zoom=10, height=240, color_discrete_sequence=['#f472b6'])
            mini_map.update_layout(mapbox_style='carto-darkmatter',
                                   margin=dict(l=0,r=0,t=0,b=0),
                                   paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(mini_map, use_container_width=True)

        with tabs[2]:
            c5, c6, c7 = st.columns(3)
            with c5: parking    = st.selectbox("Parking",    ["Yes","No"])
            with c6: lift       = st.selectbox("Lift",       ["Yes","No"])
            with c7: power_ok   = st.selectbox("Power Backup", ["Yes","No"])

        st.markdown(" ")
        predict_btn = st.button("⚡ Run Valuation", use_container_width=True, type="primary")

    with col_right:
        st.markdown("### 🔮 Valuation Output")
        if predict_btn:
            pred, sigma, df_row = run_prediction(
                seller_type, bhk_type, bhk_no, sqft,
                parking, furnishing, lift,
                city_name, latitude, longitude
            )
            cluster_id = run_clustering(df_row)

            low  = max(0, pred - 1.96*sigma)
            high = pred + 1.96*sigma

            st.markdown(f"""
            <div class='prediction-banner'>
                <div class='label'>PREDICTED MARKET VALUE</div>
                <div class='price'>{inr_format(pred)}</div>
                <div class='range'>95% CI: {inr_format(low)} — {inr_format(high)}</div>
            </div>
            """, unsafe_allow_html=True)

            mcol1, mcol2, mcol3 = st.columns(3)
            mcol1.markdown(f"""<div class='metric-card'>
                <div class='label'>PRICE / SQFT</div>
                <div class='value'>{inr_format(pred/sqft)}</div>
                <div class='delta'>per built-up foot</div></div>""",
                unsafe_allow_html=True)
            mcol2.markdown(f"""<div class='metric-card'>
                <div class='label'>UNCERTAINTY σ</div>
                <div class='value'>{(sigma/pred*100):.1f}%</div>
                <div class='delta'>perturbation-based</div></div>""",
                unsafe_allow_html=True)
            mcol3.markdown(f"""<div class='metric-card'>
                <div class='label'>MARKET CLUSTER</div>
                <div class='value'>#{cluster_id}</div>
                <div class='delta'>spatial segment</div></div>""",
                unsafe_allow_html=True)

            gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=pred/1e7,
                number={'suffix':' Cr', 'font':{'family':'Orbitron','size':28,'color':'#ffffff'}},
                title={'text':"Market Value (₹ Crore)", 'font':{'color':'#cbd5e1'}},
                gauge={
                    'axis':{'range':[0, max(5, pred/1e7*1.6)], 'tickcolor':'#64748b'},
                    'bar':{'color':'#22d3ee'},
                    'bgcolor':'rgba(0,0,0,0)',
                    'steps':[
                        {'range':[0, pred/1e7*0.6], 'color':'rgba(99,102,241,0.25)'},
                        {'range':[pred/1e7*0.6, pred/1e7*1.0], 'color':'rgba(236,72,153,0.25)'},
                        {'range':[pred/1e7*1.0, pred/1e7*1.6], 'color':'rgba(239,68,68,0.18)'},
                    ],
                    'threshold':{'line':{'color':'#ffffff','width':3},
                                 'thickness':0.8, 'value':pred/1e7}
                }))
            gauge.update_layout(paper_bgcolor='rgba(0,0,0,0)', height=280,
                                font={'color':'#e6e8ef'})
            st.plotly_chart(gauge, use_container_width=True)

            st.markdown("#### 🧠 Feature Contribution (leave-one-feature-out)")
            scaled_full = scaler.transform(df_row)
            scaled_full_df = pd.DataFrame(scaled_full, columns=feature_columns)
            base_log = model.predict(scaled_full_df)[0]
            contribs = []
            for i, col in enumerate(feature_columns):
                drop = scaled_full.copy()
                drop[0, i] = 0.0
                drop_df = pd.DataFrame(drop, columns=feature_columns)
                drop_log = model.predict(drop_df)[0]
                delta = float(np.expm1(base_log) - np.expm1(drop_log))
                contribs.append((col, delta))
            cdf = pd.DataFrame(contribs, columns=['feature','delta'])
            cdf['abs'] = cdf['delta'].abs()
            cdf = cdf.sort_values('abs', ascending=True).tail(10)
            fig = px.bar(cdf, x='delta', y='feature', orientation='h',
                         color='delta', color_continuous_scale='RdBu',
                         height=360)
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                              plot_bgcolor='rgba(0,0,0,0)',
                              font_color='#e6e8ef',
                              margin=dict(l=10,r=10,t=10,b=10),
                              coloraxis_showscale=False,
                              xaxis_title='Δ value vs feature=0 (₹)',
                              yaxis_title=None)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown("<div class='glass-panel' style='text-align:center; padding:60px 20px;'>"
                        "<div style='font-family:Orbitron; font-size:1.2rem; color:#94a3b8;'>"
                        "🛰️ Awaiting configuration</div>"
                        "<div style='color:#64748b; margin-top:8px;'>"
                        "Tune the property on the left and hit <b>Run Valuation</b>.</div></div>",
                        unsafe_allow_html=True)

# ===========================================================================
#  PAGE 2 — COMPARE ASSETS
# ===========================================================================
elif page == "Compare Assets":
    st.markdown("### 🆚 Side-by-Side Asset Valuation")
    st.markdown("<p style='color:#94a3b8'>Configure two properties — the engine runs both, "
                "diffs key metrics, and highlights the winner.</p>", unsafe_allow_html=True)

    city_list = sorted(CITY_COORDS.keys())

    # ---------- ASSET A ----------
    st.markdown("<div class='asset-card'>", unsafe_allow_html=True)
    st.markdown("<div class='asset-title'>🅰️  ASSET A</div>", unsafe_allow_html=True)
    a_tabs = st.tabs(["🏠 Property", "📍 Location", "📋 Compliance"])
    with a_tabs[0]:
        ac1, ac2, ac3 = st.columns(3)
        with ac1:
            a_seller = st.selectbox("Seller Type", ["Owner", "Agent", "Builder"], key="a_seller")
            a_bhk_type = st.selectbox("Layout", ["BHK", "RK"], key="a_bhk_type")
        with ac2:
            a_bhk_no = st.slider("Bedrooms", 1, 10, 2, key="a_bhk_no")
            a_furnishing = st.selectbox("Furnishing",
                ["Unfurnished", "Semi-Furnished", "Furnished"], key="a_furn")
        with ac3:
            a_sqft = st.number_input("Built-up (sqft)", 100, 20000, 1000, step=50, key="a_sqft")
    with a_tabs[1]:
        idx_a = city_list.index("Bangalore") if "Bangalore" in city_list else 0
        a_city = st.selectbox("City", city_list, index=idx_a, key="a_city")
        a_def_lat, a_def_lon = CITY_COORDS[a_city]
        al1, al2 = st.columns(2)
        with al1:
            a_lat = st.number_input("Latitude", value=float(a_def_lat),
                                    format="%.6f", key=f"a_lat_{a_city}")
        with al2:
            a_lon = st.number_input("Longitude", value=float(a_def_lon),
                                    format="%.6f", key=f"a_lon_{a_city}")
    with a_tabs[2]:
        ap1, ap2, ap3 = st.columns(3)
        with ap1: a_parking = st.selectbox("Parking", ["Yes","No"], key="a_park")
        with ap2: a_lift    = st.selectbox("Lift",    ["Yes","No"], key="a_lift")
        with ap3: a_power   = st.selectbox("Power Backup", ["Yes","No"], key="a_pow")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(" ")

    # ---------- ASSET B ----------
    st.markdown("<div class='asset-card'>", unsafe_allow_html=True)
    st.markdown("<div class='asset-title'>🅱️  ASSET B</div>", unsafe_allow_html=True)
    b_tabs = st.tabs(["🏠 Property", "📍 Location", "📋 Compliance"])
    with b_tabs[0]:
        bc1, bc2, bc3 = st.columns(3)
        with bc1:
            b_seller = st.selectbox("Seller Type", ["Owner", "Agent", "Builder"], key="b_seller")
            b_bhk_type = st.selectbox("Layout", ["BHK", "RK"], key="b_bhk_type")
        with bc2:
            b_bhk_no = st.slider("Bedrooms", 1, 10, 3, key="b_bhk_no")
            b_furnishing = st.selectbox("Furnishing",
                ["Unfurnished", "Semi-Furnished", "Furnished"], key="b_furn")
        with bc3:
            b_sqft = st.number_input("Built-up (sqft)", 100, 20000, 1500, step=50, key="b_sqft")
    with b_tabs[1]:
        idx_b = city_list.index("Mumbai") if "Mumbai" in city_list else 0
        b_city = st.selectbox("City", city_list, index=idx_b, key="b_city")
        b_def_lat, b_def_lon = CITY_COORDS[b_city]
        bl1, bl2 = st.columns(2)
        with bl1:
            b_lat = st.number_input("Latitude", value=float(b_def_lat),
                                    format="%.6f", key=f"b_lat_{b_city}")
        with bl2:
            b_lon = st.number_input("Longitude", value=float(b_def_lon),
                                    format="%.6f", key=f"b_lon_{b_city}")
    with b_tabs[2]:
        bp1, bp2, bp3 = st.columns(3)
        with bp1: b_parking = st.selectbox("Parking", ["Yes","No"], key="b_park")
        with bp2: b_lift    = st.selectbox("Lift",    ["Yes","No"], key="b_lift")
        with bp3: b_power   = st.selectbox("Power Backup", ["Yes","No"], key="b_pow")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(" ")
    if st.button("🔬 Run Comparison", use_container_width=True):
        pa, sa, _ = run_prediction(a_seller, a_bhk_type, a_bhk_no, a_sqft,
                                   a_parking, a_furnishing, a_lift,
                                   a_city, a_lat, a_lon)
        pb, sb, _ = run_prediction(b_seller, b_bhk_type, b_bhk_no, b_sqft,
                                   b_parking, b_furnishing, b_lift,
                                   b_city, b_lat, b_lon)

        diff = pb - pa
        winner = "A" if pa > pb else "B"
        pct = (pb-pa)/pa*100 if pa else 0

        rc1, rc2, rc3 = st.columns(3)
        rc1.markdown(f"""<div class='metric-card'><div class='label'>ASSET A</div>
            <div class='value'>{inr_format(pa)}</div>
            <div class='delta'>{inr_format(pa/a_sqft)} / sqft</div></div>""",
            unsafe_allow_html=True)
        rc2.markdown(f"""<div class='metric-card'><div class='label'>ASSET B</div>
            <div class='value'>{inr_format(pb)}</div>
            <div class='delta'>{inr_format(pb/b_sqft)} / sqft</div></div>""",
            unsafe_allow_html=True)
        rc3.markdown(f"""<div class='metric-card'>
            <div class='label'>Δ A → B</div>
            <div class='value'>{inr_format(abs(diff))}</div>
            <div class='delta'>{pct:+.1f}% • winner: Asset {winner}</div></div>""",
            unsafe_allow_html=True)

        radar = go.Figure()
        cats  = ['Price', '₹/sqft', 'Area', 'Bedrooms', 'Certainty']
        va = [pa, pa/a_sqft, a_sqft, a_bhk_no, 1-(sa/pa if pa else 0)]
        vb = [pb, pb/b_sqft, b_sqft, b_bhk_no, 1-(sb/pb if pb else 0)]
        norm = [max(va[i], vb[i]) or 1 for i in range(len(cats))]
        va_n = [va[i]/norm[i] for i in range(len(cats))]
        vb_n = [vb[i]/norm[i] for i in range(len(cats))]
        radar.add_trace(go.Scatterpolar(r=va_n+[va_n[0]], theta=cats+[cats[0]],
                                        name='Asset A', line_color='#22d3ee', fill='toself'))
        radar.add_trace(go.Scatterpolar(r=vb_n+[vb_n[0]], theta=cats+[cats[0]],
                                        name='Asset B', line_color='#f472b6', fill='toself'))
        radar.update_layout(polar=dict(bgcolor='rgba(0,0,0,0)',
                            radialaxis=dict(visible=True, range=[0,1.05], color='#64748b')),
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color='#e6e8ef', height=440,
                            legend=dict(bgcolor='rgba(0,0,0,0)'))
        st.plotly_chart(radar, use_container_width=True)

        map_df = pd.DataFrame({
            'lat':[a_lat, b_lat], 'lon':[a_lon, b_lon],
            'price':[pa, pb], 'label':['Asset A','Asset B']
        })
        fig_map = px.scatter_mapbox(map_df, lat='lat', lon='lon',
                                    color='label', size='price',
                                    hover_name='label', zoom=4, height=380,
                                    color_discrete_map={'Asset A':'#22d3ee','Asset B':'#f472b6'})
        fig_map.update_layout(mapbox_style='carto-darkmatter',
                              paper_bgcolor='rgba(0,0,0,0)',
                              margin=dict(l=0,r=0,t=0,b=0))
        st.plotly_chart(fig_map, use_container_width=True)

# ===========================================================================
#  PAGE 3 — MARKET INTELLIGENCE
# ===========================================================================
elif page == "Market Intelligence":
    st.markdown("### 🛰️ Market Intelligence Console")
    st.markdown("<p style='color:#94a3b8'>Deep-dive analytics computed directly "
                "from the deployed model over the Indian market.</p>",
                unsafe_allow_html=True)

    try:
        cm = dict(city_encoder.city_means)
    except Exception:
        cm = {}
    if not cm:
        st.warning("City encoder unavailable — market intelligence cannot be rendered.")
        st.stop()
    cm_series = pd.Series(cm).sort_values(ascending=False)
    q1, q2, q3 = cm_series.quantile([0.25, 0.50, 0.75])
    tiered = pd.DataFrame({'city': cm_series.index, 'city_mean': cm_series.values})
    def tier(x):
        if x >= q3: return 'Tier-1 (Premium)'
        if x >= q2: return 'Tier-2 (Upper)'
        if x >= q1: return 'Tier-3 (Mid)'
        return 'Tier-4 (Emerging)'
    tiered['tier'] = tiered['city_mean'].apply(tier)

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f"""<div class='metric-card'><div class='label'>CITIES IN MODEL</div>
        <div class='value'>{len(cm_series)}</div>
        <div class='delta'>encoded city means</div></div>""", unsafe_allow_html=True)
    k2.markdown(f"""<div class='metric-card'><div class='label'>GLOBAL MEAN (log)</div>
        <div class='value'>{city_encoder.global_mean:.3f}</div>
        <div class='delta'>fallback for unknown</div></div>""", unsafe_allow_html=True)
    k3.markdown(f"""<div class='metric-card'><div class='label'>Q3 / Q1 SPREAD</div>
        <div class='value'>{(q3-q1):.3f}</div>
        <div class='delta'>inter-quartile log-price</div></div>""", unsafe_allow_html=True)
    k4.markdown(f"""<div class='metric-card'><div class='label'>FEATURES</div>
        <div class='value'>{len(feature_columns)}</div>
        <div class='delta'>production vector</div></div>""", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    # ---------- Section 1 : City tiers ----------
    st.markdown("#### 1️⃣  City Tiers (quartile-classified)")
    top25 = tiered.head(25)
    fig_tier = px.bar(top25, x='city', y='city_mean', color='tier',
                      color_discrete_map={
                          'Tier-1 (Premium)':'#f472b6',
                          'Tier-2 (Upper)':'#c084fc',
                          'Tier-3 (Mid)':'#22d3ee',
                          'Tier-4 (Emerging)':'#34d399'},
                      height=420)
    fig_tier.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                           plot_bgcolor='rgba(0,0,0,0)',
                           font_color='#e6e8ef',
                           xaxis_tickangle=-45,
                           xaxis_title=None, yaxis_title='encoded city mean')
    st.plotly_chart(fig_tier, use_container_width=True)

    # ---------- Section 2 : Price Surface (High-readability map) ----------
    st.markdown("#### 2️⃣  Geographic Price Surface — 2 BHK / 1000 sqft baseline")

    @st.cache_data(show_spinner=False)
    def compute_price_surface():
        lats = np.linspace(8.0, 35.0, 22)
        lons = np.linspace(68.0, 97.0, 22)
        city_keys = list(CITY_COORDS.keys())
        city_arr = np.array([CITY_COORDS[c] for c in city_keys])
        rows = []
        for la in lats:
            for lo in lons:
                d = np.sqrt((city_arr[:,0]-la)**2 + (city_arr[:,1]-lo)**2)
                nearest_idx = int(d.argmin())
                min_d = float(d[nearest_idx])
                if min_d > 2.3:
                    continue
                nearest = city_keys[nearest_idx]
                try:
                    p, _, _ = run_prediction('Owner','BHK',2,1000,
                                             'Yes','Semi-Furnished','Yes',
                                             nearest, float(la), float(lo),
                                             n_noise=0)
                except Exception:
                    continue
                rows.append({'lat': float(la), 'lon': float(lo),
                             'price': float(p), 'nearest': nearest})
        return pd.DataFrame(rows)

    price_grid = compute_price_surface()

    city_pts = pd.DataFrame([
        {'city': c, 'lat': CITY_COORDS[c][0], 'lon': CITY_COORDS[c][1]}
        for c in CITY_COORDS
    ])

    fig_surface = go.Figure()
    fig_surface.add_trace(go.Scattermapbox(
        lat=price_grid['lat'], lon=price_grid['lon'],
        mode='markers',
        marker=dict(
            size=16, opacity=0.82,
            color=price_grid['price'],
            colorscale=[[0,'#1e3a8a'],[0.25,'#00d2ff'],[0.55,'#34d399'],
                        [0.80,'#fbbf24'],[1,'#f472b6']],
            colorbar=dict(title='₹ Price', tickfont=dict(color='#e6e8ef'),
                          title_font=dict(color='#e6e8ef'))
        ),
        text=[f"{r.nearest}<br>{inr_format(r.price)}"
              for r in price_grid.itertuples()],
        hoverinfo='text', name='Model grid'
    ))
    fig_surface.add_trace(go.Scattermapbox(
        lat=city_pts['lat'], lon=city_pts['lon'],
        mode='markers',
        marker=dict(size=6, color='#ffffff', opacity=0.75),
        text=city_pts['city'], hoverinfo='text', name='Cities'
    ))
    fig_surface.update_layout(
        mapbox_style='carto-darkmatter',
        mapbox_zoom=3.6, mapbox_center={'lat':22.0,'lon':80.0},
        height=560, margin=dict(l=0,r=0,t=0,b=0),
        paper_bgcolor='rgba(0,0,0,0)', font_color='#e6e8ef',
        legend=dict(bgcolor='rgba(0,0,0,0.3)', font=dict(color='#e6e8ef'))
    )
    st.plotly_chart(fig_surface, use_container_width=True)

    hot  = price_grid.nlargest(5, 'price')[['nearest','price','lat','lon']].reset_index(drop=True)
    cold = price_grid.nsmallest(5, 'price')[['nearest','price','lat','lon']].reset_index(drop=True)
    hot['price']  = hot['price'].apply(inr_format)
    cold['price'] = cold['price'].apply(inr_format)
    hc1, hc2 = st.columns(2)
    hc1.markdown("<div class='glass-panel'><b>🔥 Hottest corridors</b></div>",
                 unsafe_allow_html=True)
    hc1.dataframe(hot, use_container_width=True, hide_index=True)
    hc2.markdown("<div class='glass-panel'><b>❄️ Coldest corridors</b></div>",
                 unsafe_allow_html=True)
    hc2.dataframe(cold, use_container_width=True, hide_index=True)

    # ---------- Section 3 : Sensitivity (sqft & BHK) ----------
    st.markdown("#### 3️⃣  Sensitivity Surfaces — area × layout")
    s_city_list = sorted(set(CITY_COORDS.keys()) & set(cm.keys()))
    if not s_city_list:
        s_city_list = sorted(CITY_COORDS.keys())
    s_city = st.selectbox("Analyze city", s_city_list,
                          index=s_city_list.index("Bangalore") if "Bangalore" in s_city_list else 0,
                          key="sens_city")
    la, lo = CITY_COORDS[s_city]

    sqfts = np.linspace(400, 3000, 14)
    bhks = np.arange(1, 6)
    grid = []
    for s in sqfts:
        row = []
        for b in bhks:
            try:
                p, _, _ = run_prediction('Owner','BHK', int(b), float(s),
                                         'Yes','Semi-Furnished','Yes',
                                         s_city, la, lo, n_noise=0)
            except Exception:
                p = float('nan')
            row.append(p)
        grid.append(row)
    grid = np.array(grid)
    fig_heat = go.Figure(data=go.Heatmap(
        z=grid, x=[f"{b} BHK" for b in bhks],
        y=[f"{int(s)} sqft" for s in sqfts],
        colorscale='Turbo',
        colorbar=dict(title='₹', tickfont=dict(color='#e6e8ef'))))
    fig_heat.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                           plot_bgcolor='rgba(0,0,0,0)',
                           font_color='#e6e8ef', height=460,
                           title=f'Price surface — {s_city}')
    st.plotly_chart(fig_heat, use_container_width=True)

    # ---------- Section 4 : Market concentration (Lorenz / Gini) ----------
    st.markdown("#### 4️⃣  Market Concentration — Lorenz curve & Gini")
    sorted_vals = np.sort(cm_series.values)
    cum = np.cumsum(sorted_vals) / sorted_vals.sum()
    pop = np.arange(1, len(sorted_vals)+1)/len(sorted_vals)
    gini = 1 - 2*(np.trapezoid(cum, pop) if hasattr(np, 'trapezoid') else np.trapz(cum, pop))
    fig_lor = go.Figure()
    fig_lor.add_trace(go.Scatter(x=pop, y=cum, mode='lines', name='Lorenz',
                                 line=dict(color='#f472b6', width=3),
                                 fill='tozeroy', fillcolor='rgba(244,114,182,0.18)'))
    fig_lor.add_trace(go.Scatter(x=[0,1], y=[0,1], mode='lines',
                                 name='Equality', line=dict(color='#22d3ee', dash='dash')))
    fig_lor.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)',
                          font_color='#e6e8ef', height=380,
                          title=f'Market concentration across cities — Gini = {gini:.3f}',
                          xaxis_title='Cumulative share of cities',
                          yaxis_title='Cumulative share of price signal')
    st.plotly_chart(fig_lor, use_container_width=True)

    # ---------- Section 5 : City deep-dive ----------
    st.markdown("#### 5️⃣  City Deep-Dive")
    dd_city_list = sorted(set(CITY_COORDS.keys()) & set(cm.keys()))
    if not dd_city_list:
        dd_city_list = sorted(CITY_COORDS.keys())
    sel_city = st.selectbox("Select city",
                            dd_city_list,
                            index=dd_city_list.index("Bangalore") if "Bangalore" in dd_city_list else 0,
                            key="dd_city")
    la, lo = CITY_COORDS[sel_city]
    dd_p, dd_s, _ = run_prediction('Owner','BHK',2,1000,'Yes','Semi-Furnished','Yes',
                                   sel_city, la, lo)

    def haversine(lat1, lon1, lat2, lon2):
        R = 6371.0
        p = np.pi/180
        a = (0.5 - np.cos((lat2-lat1)*p)/2 +
             np.cos(lat1*p)*np.cos(lat2*p)*(1-np.cos((lon2-lon1)*p))/2)
        return 2*R*np.arcsin(np.sqrt(a))

    geo_neighbors = []
    for c, (clat, clon) in CITY_COORDS.items():
        if c == sel_city:   continue
        geo_neighbors.append((c, haversine(la, lo, clat, clon)))
    geo_neighbors = sorted(geo_neighbors, key=lambda x: x[1])[:5]
    geo_df = pd.DataFrame(geo_neighbors, columns=['city','km']).round(1)

    coord_cm = pd.Series({c: cm[c] for c in cm if c in CITY_COORDS and c != sel_city})
    if sel_city in cm:
        ref = cm[sel_city]
        coord_cm_sorted = (coord_cm - ref).abs().sort_values().head(5)
        price_neighbors = coord_cm_sorted.reset_index()
        price_neighbors.columns = ['city','delta']
    else:
        price_neighbors = pd.DataFrame({'city':[], 'delta':[]})

    d1, d2, d3 = st.columns([1,1,1])
    d1.markdown(f"""<div class='metric-card'>
        <div class='label'>{sel_city.upper()} — 2BHK/1000sqft</div>
        <div class='value'>{inr_format(dd_p)}</div>
        <div class='delta'>σ ≈ {(dd_s/dd_p*100):.1f}%</div></div>""",
        unsafe_allow_html=True)
    d2.markdown("<div class='glass-panel'><b>🗺️ Nearest cities (km)</b></div>",
                unsafe_allow_html=True)
    d2.dataframe(geo_df, use_container_width=True, hide_index=True)
    d3.markdown("<div class='glass-panel'><b>💠 Price-similar cities</b></div>",
                unsafe_allow_html=True)
    d3.dataframe(price_neighbors, use_container_width=True, hide_index=True)

# ===========================================================================
#  PAGE 4 — MODEL LAB
# ===========================================================================
elif page == "Model Lab":
    st.markdown("### 🧪 Model Laboratory")
    st.markdown("<p style='color:#94a3b8'>Inside-the-black-box diagnostics: "
                "the 12-model benchmark, CV stability, and the deployed "
                "feature surface.</p>", unsafe_allow_html=True)

    tabs = st.tabs(["📊 Benchmark", "🔁 CV Stability", "🧬 Feature Engine", "🔄 Transform Log"])

    with tabs[0]:
        if model_comparison is not None:
            st.markdown("#### 12-Model Benchmark")
            df_cmp = model_comparison.copy()
            metric_col = 'R² Score' if 'R² Score' in df_cmp.columns else df_cmp.columns[1]
            fig_cmp = px.bar(df_cmp.sort_values(metric_col),
                             x=metric_col, y=df_cmp.columns[0],
                             orientation='h', color=metric_col,
                             color_continuous_scale='Viridis',
                             height=520)
            fig_cmp.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                                  plot_bgcolor='rgba(0,0,0,0)',
                                  font_color='#e6e8ef',
                                  coloraxis_showscale=False,
                                  yaxis_title=None)
            st.plotly_chart(fig_cmp, use_container_width=True)
            st.dataframe(df_cmp, use_container_width=True, hide_index=True)
        else:
            st.info("model_comparison.csv not found — benchmark panel unavailable.")

    with tabs[1]:
        if cv_results is not None:
            st.markdown("#### Cross-Validation Stability")
            st.dataframe(cv_results, use_container_width=True, hide_index=True)
            num_cols = cv_results.select_dtypes(include=[np.number]).columns
            if len(num_cols) > 0:
                fig_cv = px.box(cv_results, y=num_cols[0], points='all',
                                color_discrete_sequence=['#22d3ee'])
                fig_cv.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                                     plot_bgcolor='rgba(0,0,0,0)',
                                     font_color='#e6e8ef', height=380)
                st.plotly_chart(fig_cv, use_container_width=True)
        else:
            st.info("cv_results.csv not found — CV panel unavailable.")

    with tabs[2]:
        st.markdown("#### Deployed Feature Vector")
        feat_df = pd.DataFrame({'index': range(len(feature_columns)),
                                'feature': feature_columns})
        st.dataframe(feat_df, use_container_width=True, hide_index=True, height=420)

        st.markdown("#### Global Feature Importance (permutation proxy)")
        base_input = pd.DataFrame([{c:0.0 for c in feature_columns}])
        base_input['square_feet'] = 1000
        base_input['log_square_feet'] = np.log1p(1000)
        base_input['bhk_no.'] = 2
        base_input['latitude'] = 20.0
        base_input['longitude'] = 78.0
        base_input['city_encoded'] = city_encoder.global_mean
        base_scaled = scaler.transform(base_input[feature_columns])
        base_scaled_df = pd.DataFrame(base_scaled, columns=feature_columns)
        base_log = model.predict(base_scaled_df)[0]
        imps = []
        for i, col in enumerate(feature_columns):
            p = base_scaled.copy()
            p[0, i] += 1.0
            p_df = pd.DataFrame(p, columns=feature_columns)
            new_log = model.predict(p_df)[0]
            imps.append((col, abs(new_log-base_log)))
        idf = pd.DataFrame(imps, columns=['feature','impact']).sort_values('impact').tail(15)
        fig_imp = px.bar(idf, x='impact', y='feature', orientation='h',
                         color='impact', color_continuous_scale='Plasma', height=440)
        fig_imp.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                              plot_bgcolor='rgba(0,0,0,0)',
                              font_color='#e6e8ef',
                              coloraxis_showscale=False,
                              yaxis_title=None,
                              xaxis_title='|Δ log-price| for +1 scaled unit')
        st.plotly_chart(fig_imp, use_container_width=True)

    with tabs[3]:
        st.markdown("#### Preprocessing Transform Log")
        st.dataframe(transform_log, use_container_width=True, hide_index=True, height=420)

# ===========================================================================
#  PAGE 5 — ABOUT
# ===========================================================================
elif page == "About":
    st.markdown("### ℹ️ About PropIntel AI")
    st.markdown(f"""
<div class='glass-panel'>
<p><b>PropIntel AI</b> is an end-to-end neural valuation engine for Indian real estate,
produced by the pipeline in <code>Untitled14.ipynb</code> (Steps 1–9).</p>

<ul>
  <li><b>Data pipeline</b>: cleaning, outlier suppression, log-transform of price & area,
      frequency target-encoded cities, label-encoded categoricals, engineered
      <code>price_per_sqft</code>, <code>log_square_feet</code>.</li>
  <li><b>Clustering</b>: KMeans / Hierarchical / DBSCAN on spatial-area features —
      best model saved and re-applied at inference.</li>
  <li><b>Benchmark</b>: 12 regressors — Linear, Ridge, Lasso, ElasticNet, KNN,
      Decision Tree, Random Forest, Gradient Boosting, AdaBoost, XGBoost,
      LightGBM, CatBoost — with cross-validation stability and Bayesian tuning.</li>
  <li><b>Deployed</b>: <code>{model_name}</code> ({len(feature_columns)} features,
      StandardScaler normalization, log-price target).</li>
  <li><b>Inference</b>: pipeline in this app is byte-identical to Step 9 of the notebook —
      no hallucinated features, no shortcuts.</li>
</ul>
</div>
""", unsafe_allow_html=True)
    st.markdown(" ")
    ab1, ab2, ab3 = st.columns(3)
    ab1.markdown(f"<div class='metric-card'><div class='label'>MODELS BENCHMARKED</div>"
                 f"<div class='value'>12</div><div class='delta'>full suite</div></div>",
                 unsafe_allow_html=True)
    ab2.markdown(f"<div class='metric-card'><div class='label'>FEATURES DEPLOYED</div>"
                 f"<div class='value'>{len(feature_columns)}</div>"
                 f"<div class='delta'>scaled • encoded</div></div>",
                 unsafe_allow_html=True)
    ab3.markdown(f"<div class='metric-card'><div class='label'>CITIES INDEXED</div>"
                 f"<div class='value'>{len(CITY_COORDS)}</div>"
                 f"<div class='delta'>coordinate-mapped</div></div>",
                 unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# FOOTER
# ---------------------------------------------------------------------------
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align:center; font-family:JetBrains Mono; font-size:.75rem;
            color:#64748b; letter-spacing:1.2px;'>
    PROPINTEL AI • v2.0 • NEURAL VALUATION ENGINE • INDIAN PROPERTY MARKET
</div>
""", unsafe_allow_html=True)

print("✅ app.py written successfully")
print(f"   Model: {model_name}")
print(f"   Features: {len(feature_columns)}")
print(f"   Cities: {len(CITY_COORDS)}")
