
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from streamlit_folium import st_folium
import pickle
import json
import os
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG — must be first Streamlit command
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Traffic Accident Intelligence | India 2022",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────────────────────
# DESIGN SYSTEM — dark navy + signal red + data amber
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0a0e1a;
    color: #e8eaf0;
}
.main { background-color: #0a0e1a; }
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1226 0%, #0a0e1a 100%);
    border-right: 1px solid #1e2847;
}

/* ── Typography ── */
h1, h2, h3 { font-family: 'Space Grotesk', sans-serif; }

/* ── Metric cards ── */
.metric-card {
    background: linear-gradient(135deg, #111827 0%, #1a2236 100%);
    border: 1px solid #1e2847;
    border-radius: 12px;
    padding: 1.2rem 1.2rem;
    position: relative;
    overflow: hidden;
    min-height: 110px;
    height: 110px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-sizing: border-box;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.metric-card.red::before   { background: linear-gradient(90deg, #e53e3e, #fc8181); }
.metric-card.amber::before { background: linear-gradient(90deg, #d97706, #fbbf24); }
.metric-card.blue::before  { background: linear-gradient(90deg, #2563eb, #60a5fa); }
.metric-card.green::before { background: linear-gradient(90deg, #059669, #34d399); }
.metric-card.purple::before{ background: linear-gradient(90deg, #7c3aed, #a78bfa); }

.metric-label {
    font-size: 0.72rem;
    letter-spacing: 0.08em;
    color: #6b7280;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    line-height: 1.1;
    margin-bottom: 0.3rem;
    word-break: break-all;
    overflow-wrap: break-word;
    white-space: normal;
}
.metric-sub {
    font-size: 0.78rem;
    color: #9ca3af;
}
.metric-card.red   .metric-value { color: #fc8181; }
.metric-card.amber .metric-value { color: #fbbf24; }
.metric-card.blue  .metric-value { color: #60a5fa; }
.metric-card.green .metric-value { color: #34d399; }
.metric-card.purple .metric-value { color: #a78bfa; }

/* ── Section headers ── */
.section-header {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 600;
    color: #e8eaf0;
    margin: 2rem 0 1rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #1e2847;
}

/* ── Risk badges ── */
.badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.badge-extreme { background: rgba(239,68,68,0.15);  color: #f87171; border: 1px solid rgba(239,68,68,0.3); }
.badge-high    { background: rgba(245,158,11,0.15); color: #fbbf24; border: 1px solid rgba(245,158,11,0.3); }
.badge-medium  { background: rgba(59,130,246,0.15); color: #60a5fa; border: 1px solid rgba(59,130,246,0.3); }
.badge-low     { background: rgba(16,185,129,0.15); color: #34d399; border: 1px solid rgba(16,185,129,0.3); }

/* ── Prediction box ── */
.pred-box {
    background: linear-gradient(135deg, #111827, #1a2236);
    border: 1px solid #1e2847;
    border-radius: 16px;
    padding: 1.8rem;
    text-align: center;
}
.pred-score {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 4rem;
    font-weight: 700;
    line-height: 1;
    background: linear-gradient(135deg, #e53e3e, #fbbf24);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* ── Sidebar nav ── */
.sidebar-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #60a5fa;
    padding: 0.5rem 0 1rem 0;
    border-bottom: 1px solid #1e2847;
    margin-bottom: 1rem;
}

/* ── Streamlit overrides ── */
.stSelectbox > div > div, .stSlider > div, .stNumberInput > div {
    background: #111827 !important;
    border-color: #1e2847 !important;
    color: #e8eaf0 !important;
}
.stButton > button {
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
    font-family: 'Inter', sans-serif;
    width: 100%;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #3b82f6, #2563eb);
    transform: translateY(-1px);
}
div[data-testid="stMetric"] {
    background: #111827;
    border: 1px solid #1e2847;
    border-radius: 10px;
    padding: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("Layer3_FINAL_100Cities_Master.xlsx")
    return df

@st.cache_resource
def load_models():
    models = {}
    model_dir = Path("saved_models")
    try:
        with open(model_dir / "model1_severity_classifier.pkl", "rb") as f:
            models["classifier"] = pickle.load(f)
        with open(model_dir / "model2_risk_scorer.pkl", "rb") as f:
            models["scorer"] = pickle.load(f)
        with open(model_dir / "model3_accident_forecaster.pkl", "rb") as f:
            models["forecaster"] = pickle.load(f)
        with open(model_dir / "scaler.pkl", "rb") as f:
            models["scaler"] = pickle.load(f)
        with open(model_dir / "imputer.pkl", "rb") as f:
            models["imputer"] = pickle.load(f)
        with open(model_dir / "label_encoder.pkl", "rb") as f:
            models["encoder"] = pickle.load(f)
        with open(model_dir / "feature_list.json", "r") as f:
            models["features"] = json.load(f)
        models["loaded"] = True
    except Exception as e:
        models["loaded"] = False
        models["error"] = str(e)
    return models

df     = load_data()
models = load_models()

# ─────────────────────────────────────────────────────────────────────────────
# CITY COORDINATES
# ─────────────────────────────────────────────────────────────────────────────
CITY_COORDS = {
    'Agra':(28.6139,77.2090),'Ahmedabad':(23.0225,72.5714),'Prayagraj':(25.4358,81.8463),
    'Amritsar':(31.6340,74.8723),'Asansol Durgapur':(23.6833,86.9667),
    'Aurangabad':(19.8762,75.3433),'Bengaluru':(12.9716,77.5946),'Bhopal':(23.2599,77.4126),
    'Chandigarh':(30.7333,76.7794),'Chennai':(13.0827,80.2707),'Coimbatore':(11.0168,76.9558),
    'Delhi':(28.6139,77.2090),'Dhanbad':(23.7957,86.4304),'Faridabad':(28.4089,77.3178),
    'Ghaziabad':(28.6692,77.4538),'Gwalior':(26.2183,78.1828),'Hyderabad':(17.3850,78.4867),
    'Indore':(22.7196,75.8577),'Jabalpur':(23.1815,79.9864),'Jaipur':(26.9124,75.7873),
    'Jamshedpur':(22.8046,86.2029),'Jodhpur':(26.2389,73.0243),'Kannur':(11.8745,75.3704),
    'Kanpur':(26.4499,80.3319),'Kozhikode':(11.2588,75.7804),'Kochi':(9.9312,76.2673),
    'Kolkata':(22.5726,88.3639),'Kollam':(8.8932,76.6141),'Kota':(25.2138,75.8648),
    'Lucknow':(26.8467,80.9462),'Ludhiana':(30.9010,75.8573),'Madurai':(9.9252,78.1198),
    'Malappuram':(11.0510,76.0711),'Meerut':(28.9845,77.7064),'Mumbai':(19.0760,72.8777),
    'Nagpur':(21.1458,79.0882),'Nashik':(19.9975,73.7898),'Patna':(25.5941,85.1376),
    'Pune':(18.5204,73.8567),'Raipur':(21.2514,81.6296),'Rajkot':(22.3039,70.8022),
    'Srinagar':(34.0837,74.7973),'Surat':(21.1702,72.8311),'Thiruvananthapuram':(8.5241,76.9366),
    'Thrissur':(10.5276,76.2144),'Tiruchirappalli':(10.7905,78.7047),'Vadodara':(22.3072,73.1812),
    'Varanasi':(25.3176,82.9739),'Vijayawada':(16.5062,80.6480),'Visakhapatnam':(17.6868,83.2185),
    'Salem':(11.6643,78.1460),'Tiruppur':(11.1085,77.3411),'Erode':(11.3410,77.7172),
    'Vellore':(12.9165,79.1325),'Mangaluru':(12.9141,74.8560),'Mysuru':(12.2958,76.6394),
    'Hubballi-Dharwad':(15.3647,75.1240),'Belagavi':(15.8497,74.4977),
    'Davangere':(14.4644,75.9218),'Tumakuru':(13.3379,77.1173),'Guntur':(16.3008,80.4428),
    'Nellore':(14.4426,79.9865),'Kurnool':(15.8281,78.0373),'Rajahmundry':(17.0005,81.8040),
    'Tirupati':(13.6288,79.4192),'Warangal':(17.9784,79.5941),'Kolhapur':(16.7050,74.2433),
    'Solapur':(17.6805,75.9064),'Amravati':(20.9333,77.7500),'Nanded':(19.1383,77.3210),
    'Sangli':(16.8524,74.5815),'Bhilai':(21.1938,81.3509),'Durg':(21.1904,81.2849),
    'Ranchi':(23.3441,85.3096),'Bokaro':(23.6693,86.1511),'Bhubaneswar':(20.2961,85.8245),
    'Cuttack':(20.4625,85.8828),'Guwahati':(26.1445,91.7362),'Siliguri':(26.7271,88.3953),
    'Durgapur':(23.5204,87.3119),'Jalandhar':(31.3260,75.5762),'Patiala':(30.3398,76.3869),
    'Dehradun':(30.3165,78.0322),'Jammu':(32.7266,74.8570),'Ajmer':(26.4499,74.6399),
    'Alwar':(27.5530,76.6346),'Bikaner':(28.0229,73.3119),'Bharatpur':(27.2152,77.4941),
    'Udaipur':(24.5854,73.7125),'Satna':(24.5694,80.8322),'Rewa':(24.5369,81.2963),
    'Bareilly':(28.3670,79.4304),'Moradabad':(28.8386,78.7733),'Aligarh':(27.8974,78.0880),
    'Gorakhpur':(26.7606,83.3732),'Jhansi':(25.4484,78.5685),'Mathura':(27.4924,77.6737),
    'Firozabad':(27.1591,78.3957),'Asansol':(23.6833,86.9667),'Vasai Virar':(19.3919,72.8397),
}

RISK_COLORS = {
    'Extreme': '#ef4444',
    'High':    '#f59e0b',
    'Medium':  '#3b82f6',
    'Low':     '#10b981'
}

def get_risk_color(score):
    if score >= 75:   return '#ef4444'
    elif score >= 50: return '#f59e0b'
    elif score >= 25: return '#3b82f6'
    else:             return '#10b981'

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🚦 Traffic Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.72rem;color:#6b7280;margin-bottom:1.5rem;">India Road Accident Analysis 2022</div>', unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["Overview", "Hotspot Map", "City Analysis", "Risk Predictor", "What-If Simulator"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown('<div style="font-size:0.72rem;color:#6b7280;">DATA SCOPE</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.85rem;color:#9ca3af;margin-top:0.3rem;">100 Indian Cities<br>Year: 2022<br>Source: MoRTH + OpenCity</div>', unsafe_allow_html=True)

    st.markdown("---")
    risk_filter = st.multiselect(
        "Filter by Risk Level",
        options=["Extreme", "High", "Medium", "Low"],
        default=["Extreme", "High", "Medium", "Low"]
    )

    df_filtered = df[df["risk_score_label"].isin(risk_filter)] if risk_filter else df

    if len(df_filtered) < len(df):
        st.markdown(f'<div style="background:rgba(59,130,246,0.1);border:1px solid #1e2847;border-radius:8px;padding:0.6rem;font-size:0.75rem;color:#60a5fa;margin-top:0.5rem;">Showing <b>{len(df_filtered)}</b> of 100 cities</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:0.72rem;color:#4b5563;margin-top:0.5rem;">All 100 cities shown</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE 1: OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────
if page == "Overview":

    # Hero
    st.markdown("""
    <div style="padding: 2.5rem 0 1.5rem 0;">
        <div style="font-size:0.72rem;letter-spacing:0.12em;color:#6b7280;text-transform:uppercase;margin-bottom:0.6rem;">
            B.Tech CSE (Data Science) — Group Project
        </div>
        <h1 style="font-size:2.4rem;font-weight:700;line-height:1.1;margin:0 0 0.6rem 0;color:#e8eaf0;">
            Traffic Accident<br>
            <span style="color:#ef4444;">Hotspot</span> & Severity Engine
        </h1>
        <p style="color:#6b7280;font-size:1rem;max-width:560px;line-height:1.6;">
            Analysing 100 Indian cities using machine learning to detect accident
            hotspots, predict severity, and simulate intervention outcomes.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Key metrics
    total_deaths    = int(df_filtered["deaths_2022"].sum())
    total_accidents = int(df_filtered["accidents_2022"].sum())
    total_injured   = int(df_filtered["injured_2022"].sum())
    extreme_cities  = int((df_filtered["risk_score_label"] == "Extreme").sum())
    high_cities     = int((df_filtered["risk_score_label"] == "High").sum())
    avg_risk        = df_filtered["city_risk_score"].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""<div class="metric-card red">
            <div class="metric-label">Total Deaths</div>
            <div class="metric-value">{total_deaths:,}</div>
            <div class="metric-sub">Across 100 cities</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card amber">
            <div class="metric-label">Total Accidents</div>
            <div class="metric-value">{total_accidents:,}</div>
            <div class="metric-sub">Reported in 2022</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-card blue">
            <div class="metric-label">Total Injured</div>
            <div class="metric-value">{total_injured:,}</div>
            <div class="metric-sub">Across 100 cities</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-card red">
            <div class="metric-label">Extreme Risk Cities</div>
            <div class="metric-value">{extreme_cities}</div>
            <div class="metric-sub">Score ≥ 75/100</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        st.markdown(f"""<div class="metric-card purple">
            <div class="metric-label">Avg Risk Score</div>
            <div class="metric-value">{avg_risk:.1f}</div>
            <div class="metric-sub">Out of 100</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts row
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown('<div class="section-header">Top 20 Cities by Deaths</div>', unsafe_allow_html=True)
        top20 = df_filtered.nlargest(20, "deaths_2022")
        fig = px.bar(
            top20, x="deaths_2022", y="city",
            orientation="h",
            color="risk_score_label",
            color_discrete_map=RISK_COLORS,
            labels={"deaths_2022": "Deaths (2022)", "city": ""},
            hover_data=["accidents_2022", "city_risk_score"]
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            legend=dict(bgcolor="rgba(0,0,0,0)", title="Risk Level"),
            xaxis=dict(gridcolor="#1e2847", color="#6b7280"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)", color="#9ca3af"),
            height=480,
            margin=dict(l=0, r=20, t=10, b=10)
        )
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Risk Distribution</div>', unsafe_allow_html=True)
        risk_counts = df_filtered["risk_score_label"].value_counts().reset_index()
        risk_counts.columns = ["Risk", "Cities"]
        fig2 = px.pie(
            risk_counts, values="Cities", names="Risk",
            color="Risk",
            color_discrete_map=RISK_COLORS,
            hole=0.55
        )
        fig2.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
            height=260,
            margin=dict(l=0, r=0, t=10, b=10)
        )
        fig2.update_traces(textfont_color="#e8eaf0")
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="section-header">Weather Risk</div>', unsafe_allow_html=True)
        weather_counts = df_filtered["weather_risk_from_api"].value_counts().reset_index()
        weather_counts.columns = ["Weather Risk", "Cities"]
        fig3 = px.bar(
            weather_counts, x="Weather Risk", y="Cities",
            color_discrete_sequence=["#3b82f6"],
        )
        fig3.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            xaxis=dict(gridcolor="#1e2847", color="#6b7280"),
            yaxis=dict(gridcolor="#1e2847", color="#6b7280"),
            height=200,
            margin=dict(l=0, r=0, t=10, b=10),
            showlegend=False
        )
        st.plotly_chart(fig3, use_container_width=True)

    # 3D Scatter
    st.markdown('<div class="section-header">3D Risk Landscape — Accidents × Deaths × Injured</div>', unsafe_allow_html=True)
    df_3d = df_filtered.dropna(subset=["accidents_2022", "deaths_2022", "injured_2022"])
    fig_3d = px.scatter_3d(
        df_3d,
        x="accidents_2022", y="deaths_2022", z="injured_2022",
        color="risk_score_label",
        color_discrete_map=RISK_COLORS,
        size="city_risk_score",
        hover_name="city",
        opacity=0.85,
        labels={
            "accidents_2022": "Accidents",
            "deaths_2022":    "Deaths",
            "injured_2022":   "Injured",
            "risk_score_label": "Risk"
        },
        title=""
    )
    fig_3d.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#9ca3af", family="Inter"),
        scene=dict(
            xaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="#1e2847", color="#6b7280"),
            yaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="#1e2847", color="#6b7280"),
            zaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="#1e2847", color="#6b7280"),
            bgcolor="rgba(0,0,0,0)"
        ),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        height=520,
        margin=dict(l=0, r=0, t=10, b=10)
    )
    st.plotly_chart(fig_3d, use_container_width=True)
    st.caption("Rotate the 3D chart by clicking and dragging. Each sphere = one city. Sphere size = risk score.")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE 2: HOTSPOT MAP
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Hotspot Map":

    st.markdown('<h2 style="font-family:Space Grotesk;font-weight:700;margin-bottom:0.3rem;">Interactive Hotspot Map</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:#6b7280;margin-bottom:1.5rem;">Click any city marker to see detailed accident data. Circle size indicates risk score.</p>', unsafe_allow_html=True)

    # Map controls
    mc1, mc2 = st.columns([2, 1])
    with mc1:
        map_risk_filter = st.multiselect(
            "Show risk levels",
            ["Extreme", "High", "Medium", "Low"],
            default=["Extreme", "High", "Medium", "Low"],
            key="map_risk"
        )
    with mc2:
        show_labels = st.toggle("Show city names", value=False)

    # Build Folium map
    m = folium.Map(
        location=[20.5937, 78.9629],
        zoom_start=5,
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Esri"
    )

    df_map = df_filtered[df_filtered["risk_score_label"].isin(map_risk_filter)]

    for _, row in df_map.iterrows():
        city = row["city"]
        if city not in CITY_COORDS:
            continue
        lat, lon  = CITY_COORDS[city]
        score     = row["city_risk_score"]
        color     = get_risk_color(score)
        popup_html = f"""
        <div style='font-family:Arial;min-width:220px;background:#1a1a2e;color:#e8eaf0;padding:12px;border-radius:8px;'>
            <b style='font-size:14px;color:{color}'>{city}</b>
            <hr style='border-color:#333;margin:6px 0'>
            <b>Risk Score:</b> {score:.1f}/100<br>
            <b>Risk Level:</b> {row['risk_score_label']}<br>
            <b>Deaths 2022:</b> {int(row['deaths_2022']):,}<br>
            <b>Accidents 2022:</b> {int(row['accidents_2022']):,}<br>
            <b>Injured 2022:</b> {int(row['injured_2022']):,}<br>
            <b>Weather:</b> {row.get('weather_main','N/A')}
        </div>
        """
        radius = 6 + score / 10
        folium.CircleMarker(
            location=[lat, lon],
            radius=radius,
            color="white", weight=1.5,
            fill=True, fill_color=color, fill_opacity=0.85,
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=f"{city}: {score:.0f}/100"
        ).add_to(m)

        if show_labels:
            folium.Marker(
                location=[lat + 0.3, lon],
                icon=folium.DivIcon(
                    html=f"<div style='font-size:8px;color:#e8eaf0;white-space:nowrap;'>{city}</div>",
                    icon_size=(80, 12)
                )
            ).add_to(m)

    # Legend
    legend = """
    <div style='position:fixed;bottom:30px;left:30px;z-index:1000;
                background:rgba(10,14,26,0.95);padding:14px;border-radius:10px;
                border:1px solid #1e2847;font-family:Arial;font-size:12px;color:#e8eaf0;'>
        <b style='color:#60a5fa'>City Risk Score</b><br><br>
        <span style='color:#ef4444'>●</span> Extreme (75–100)<br>
        <span style='color:#f59e0b'>●</span> High (50–74)<br>
        <span style='color:#3b82f6'>●</span> Medium (25–49)<br>
        <span style='color:#10b981'>●</span> Low (0–24)<br>
        <small style='color:#6b7280'>Size = risk score<br>Click for details</small>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend))

    st_folium(m, width=None, height=560, returned_objects=[])

    # Hotspot table below map
    st.markdown('<div class="section-header">Top Hotspot Cities</div>', unsafe_allow_html=True)
    hotspot_df = df_filtered[df_filtered["risk_score_label"].isin(["Extreme", "High"])].sort_values(
        "city_risk_score", ascending=False
    )[["city", "city_risk_score", "risk_score_label", "deaths_2022", "accidents_2022", "state"]]
    hotspot_df.columns = ["City", "Risk Score", "Risk Level", "Deaths", "Accidents", "State"]
    st.dataframe(
        hotspot_df.reset_index(drop=True),
        use_container_width=True,
        hide_index=True
    )

# ─────────────────────────────────────────────────────────────────────────────
# PAGE 3: CITY ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
elif page == "City Analysis":

    st.markdown('<h2 style="font-family:Space Grotesk;font-weight:700;margin-bottom:0.3rem;">City Deep Dive</h2>', unsafe_allow_html=True)

    selected_city = st.selectbox(
        "Select a city to analyse",
        options=sorted(df_filtered["city"].tolist()) if len(df_filtered) > 0 else sorted(df["city"].tolist()),
        index=sorted(df["city"].tolist()).index("Delhi")
    )

    row = df[df["city"] == selected_city].iloc[0]
    score = row["city_risk_score"]
    color = get_risk_color(score)

    # City header
    badge_class = f"badge-{row['risk_score_label'].lower()}"
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#111827,#1a2236);border:1px solid #1e2847;
                border-radius:16px;padding:1.6rem 2rem;margin:1rem 0;">
        <div style="display:flex;align-items:center;gap:1rem;flex-wrap:wrap;">
            <div>
                <div style="font-family:'Space Grotesk',sans-serif;font-size:1.8rem;font-weight:700;color:#e8eaf0;">
                    {selected_city}
                </div>
                <div style="color:#6b7280;font-size:0.9rem;margin-top:0.2rem;">
                    {row.get('state','India')} · Data Source: {row.get('data_availability','MoRTH + OpenCity')}
                </div>
            </div>
            <div style="margin-left:auto;text-align:center;">
                <div style="font-family:'Space Grotesk',sans-serif;font-size:3rem;font-weight:700;color:{color};line-height:1;">
                    {score:.1f}
                </div>
                <div style="font-size:0.72rem;color:#6b7280;letter-spacing:0.06em;">RISK SCORE / 100</div>
                <span class="badge {badge_class}">{row['risk_score_label']} Risk</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Metrics
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""<div class="metric-card red">
            <div class="metric-label">Deaths</div>
            <div class="metric-value">{int(row['deaths_2022']):,}</div>
            <div class="metric-sub">Rank #{int(row['deaths_ranking_2022']) if pd.notna(row.get('deaths_ranking_2022')) else 'N/A'}</div>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""<div class="metric-card amber">
            <div class="metric-label">Accidents</div>
            <div class="metric-value">{int(row['accidents_2022']):,}</div>
            <div class="metric-sub">Rank #{int(row['accidents_ranking_2022']) if pd.notna(row.get('accidents_ranking_2022')) else 'N/A'}</div>
        </div>""", unsafe_allow_html=True)
    with m3:
        st.markdown(f"""<div class="metric-card blue">
            <div class="metric-label">Injured</div>
            <div class="metric-value">{int(row['injured_2022']):,}</div>
            <div class="metric-sub">Rank #{int(row['injured_ranking_2022']) if pd.notna(row.get('injured_ranking_2022')) else 'N/A'}</div>
        </div>""", unsafe_allow_html=True)
    with m4:
        death_rate = (row['deaths_2022'] / row['accidents_2022'] * 100) if row['accidents_2022'] > 0 else 0
        st.markdown(f"""<div class="metric-card purple">
            <div class="metric-label">Death Rate</div>
            <div class="metric-value">{death_rate:.1f}%</div>
            <div class="metric-sub">Deaths per accident</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Comparison chart
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-header">How does this city compare?</div>', unsafe_allow_html=True)
        top10 = df_filtered.nlargest(10, "deaths_2022")[["city", "deaths_2022", "risk_score_label"]].copy()
        if selected_city not in top10["city"].values:
            city_row_df = df[df["city"] == selected_city][["city", "deaths_2022", "risk_score_label"]]
            top10 = pd.concat([top10, city_row_df]).reset_index(drop=True)

        top10["highlight"] = top10["city"].apply(
            lambda x: "Selected" if x == selected_city else x
        )
        bar_colors = [color if c == selected_city else "#1e2847" for c in top10["city"]]
        fig_cmp = go.Figure(go.Bar(
            x=top10["deaths_2022"],
            y=top10["city"],
            orientation="h",
            marker_color=bar_colors,
            text=top10["deaths_2022"].apply(lambda x: f"{int(x):,}"),
            textposition="outside",
            textfont=dict(color="#9ca3af", size=10)
        ))
        fig_cmp.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            xaxis=dict(gridcolor="#1e2847", color="#6b7280"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)", color="#9ca3af"),
            height=360, margin=dict(l=0, r=60, t=10, b=10),
            showlegend=False
        )
        st.plotly_chart(fig_cmp, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-header">Risk Profile Radar</div>', unsafe_allow_html=True)
        # Normalize city metrics vs max for radar
        metrics = ["accidents_2022", "deaths_2022", "injured_2022", "city_risk_score"]
        labels  = ["Accidents", "Deaths", "Injured", "Risk Score"]
        city_vals = []
        for m_col in metrics:
            max_v = df[m_col].max()
            city_vals.append((row[m_col] / max_v * 100) if max_v > 0 else 0)

        fig_radar = go.Figure(go.Scatterpolar(
            r=city_vals + [city_vals[0]],
            theta=labels + [labels[0]],
            fill="toself",
            fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.2)",
            line=dict(color=color, width=2),
            name=selected_city
        ))
        fig_radar.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(visible=True, range=[0,100], gridcolor="#1e2847", color="#6b7280"),
                angularaxis=dict(gridcolor="#1e2847", color="#9ca3af")
            ),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            showlegend=False,
            height=360,
            margin=dict(l=40, r=40, t=30, b=30)
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # Weather info
    if pd.notna(row.get("weather_main")):
        st.markdown('<div class="section-header">Current Weather Conditions (Live API)</div>', unsafe_allow_html=True)
        wc1, wc2, wc3, wc4 = st.columns(4)
        with wc1:
            st.metric("Condition",    str(row.get("weather_main","N/A")))
        with wc2:
            temp = row.get("temperature_c")
            st.metric("Temperature",  f"{temp:.1f}°C" if pd.notna(temp) else "N/A")
        with wc3:
            hum = row.get("humidity_pct")
            st.metric("Humidity",     f"{int(hum)}%" if pd.notna(hum) else "N/A")
        with wc4:
            wind = row.get("wind_speed_ms")
            st.metric("Wind Speed",   f"{wind:.1f} m/s" if pd.notna(wind) else "N/A")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE 4: RISK PREDICTOR
# ─────────────────────────────────────────────────────────────────────────────
elif page == "Risk Predictor":

    st.markdown('<h2 style="font-family:Space Grotesk;font-weight:700;margin-bottom:0.3rem;">ML Risk Predictor</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:#6b7280;margin-bottom:1.5rem;">Enter city data to get an instant ML-powered risk prediction. Powered by trained Random Forest and XGBoost models from Layer 4.</p>', unsafe_allow_html=True)

    if not models["loaded"]:
        st.error(f"Models not found. Make sure the `saved_models/` folder is in the same directory as this app. Error: {models.get('error','')}")
    else:
        col_form, col_result = st.columns([1, 1])

        with col_form:
            st.markdown('<div class="section-header">Enter City Data</div>', unsafe_allow_html=True)

            pred_city = st.selectbox("Select City (auto-fills data)", ["Manual Input"] + sorted(df["city"].tolist()))

            if pred_city != "Manual Input":
                city_data = df[df["city"] == pred_city].iloc[0]
                default_acc  = int(city_data["accidents_2022"])
                default_dth  = int(city_data["deaths_2022"])
                default_inj  = int(city_data["injured_2022"])
                default_temp = float(city_data["temperature_c"]) if pd.notna(city_data.get("temperature_c")) else 28.0
                default_hum  = int(city_data["humidity_pct"])    if pd.notna(city_data.get("humidity_pct"))  else 60
                default_wind = float(city_data["wind_speed_ms"]) if pd.notna(city_data.get("wind_speed_ms")) else 3.0
            else:
                default_acc, default_dth, default_inj = 1000, 150, 800
                default_temp, default_hum, default_wind = 28.0, 60, 3.0

            inp_acc  = st.number_input("Total Accidents (2022)",  value=default_acc,  min_value=0, step=10)
            inp_dth  = st.number_input("Total Deaths (2022)",     value=default_dth,  min_value=0, step=1)
            inp_inj  = st.number_input("Total Injured (2022)",    value=default_inj,  min_value=0, step=10)
            inp_temp = st.slider("Temperature (°C)",      min_value=-5.0, max_value=48.0, value=default_temp, step=0.5)
            inp_hum  = st.slider("Humidity (%)",           min_value=0,    max_value=100,  value=default_hum)
            inp_wind = st.slider("Wind Speed (m/s)",       min_value=0.0,  max_value=20.0, value=default_wind, step=0.1)

            predict_btn = st.button("🔍 Predict Risk Level")

        with col_result:
            st.markdown('<div class="section-header">Prediction Result</div>', unsafe_allow_html=True)

            if predict_btn:
                try:
                    # Build feature vector
                    death_rate  = inp_dth / inp_acc if inp_acc > 0 else 0
                    injury_rate = inp_inj / inp_acc if inp_acc > 0 else 0
                    dti_ratio   = inp_dth / inp_inj if inp_inj > 0 else 0

                    input_dict = {
                        "accidents_2022":          inp_acc,
                        "deaths_2022":             inp_dth,
                        "injured_2022":            inp_inj,
                        "death_rate":              death_rate,
                        "injury_rate":             injury_rate,
                        "deaths_to_injured_ratio": dti_ratio,
                        "log_accidents":           np.log1p(inp_acc),
                        "log_deaths":              np.log1p(inp_dth),
                        "temperature_c":           inp_temp,
                        "humidity_pct":            inp_hum,
                        "wind_speed_ms":           inp_wind,
                        "feels_like_c":            inp_temp - 2,
                        "weather_encoded":         0,
                        "is_high_weather_risk":    0,
                        "is_dbscan_hotspot":       0,
                        "kmeans_cluster":          1,
                    }

                    features = models["features"]
                    X_in     = pd.DataFrame([{f: input_dict.get(f, 0) for f in features}])
                    X_imp    = pd.DataFrame(models["imputer"].transform(X_in), columns=features)
                    X_sc     = pd.DataFrame(models["scaler"].transform(X_imp), columns=features)

                    pred_class = models["classifier"].predict(X_sc)[0]
                    pred_label = models["encoder"].inverse_transform([pred_class])[0]
                    pred_proba = models["classifier"].predict_proba(X_sc)[0]
                    confidence = float(pred_proba.max() * 100)
                    pred_score = float(np.clip(models["scorer"].predict(X_sc)[0], 0, 100))

                    result_color = get_risk_color(pred_score)

                    st.markdown(f"""
                    <div class="pred-box">
                        <div class="pred-score">{pred_score:.1f}</div>
                        <div style="color:#6b7280;font-size:0.8rem;margin-top:0.3rem;">Risk Score / 100</div>
                        <div style="margin:1rem 0;">
                            <span class="badge badge-{pred_label.lower()}" style="font-size:1rem;padding:0.4rem 1.2rem;">
                                {pred_label} Risk
                            </span>
                        </div>
                        <div style="color:#6b7280;font-size:0.85rem;">Model Confidence: {confidence:.1f}%</div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)

                    # Confidence bar per class
                    st.markdown("**Probability per class:**")
                    class_names = models["encoder"].classes_
                    for cls, prob in sorted(zip(class_names, pred_proba), key=lambda x: -x[1]):
                        bar_color = RISK_COLORS.get(cls, "#6b7280")
                        pct = prob * 100
                        st.markdown(f"""
                        <div style="margin-bottom:0.6rem;">
                            <div style="display:flex;justify-content:space-between;
                                        font-size:0.8rem;color:#9ca3af;margin-bottom:0.2rem;">
                                <span>{cls}</span><span>{pct:.1f}%</span>
                            </div>
                            <div style="background:#1e2847;border-radius:4px;height:8px;overflow:hidden;">
                                <div style="background:{bar_color};width:{pct}%;height:100%;border-radius:4px;
                                            transition:width 0.5s ease;"></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Prediction error: {e}")
            else:
                st.markdown("""
                <div style="background:#111827;border:1px dashed #1e2847;border-radius:12px;
                            padding:3rem;text-align:center;color:#4b5563;">
                    <div style="font-size:2.5rem;margin-bottom:0.8rem;">🤖</div>
                    <div>Fill in the form and click<br><b style="color:#60a5fa">Predict Risk Level</b></div>
                </div>
                """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE 5: WHAT-IF SIMULATOR
# ─────────────────────────────────────────────────────────────────────────────
elif page == "What-If Simulator":

    st.markdown('<h2 style="font-family:Space Grotesk;font-weight:700;margin-bottom:0.3rem;">What-If Simulator</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:#6b7280;margin-bottom:1.5rem;">Simulate interventions: what if accidents reduce by 30%? The ML model answers instantly.</p>', unsafe_allow_html=True)

    city_list_sim = sorted(df_filtered["city"].tolist()) if len(df_filtered) > 0 else sorted(df["city"].tolist())
    default_idx = city_list_sim.index("Delhi") if "Delhi" in city_list_sim else 0
    sim_city = st.selectbox("Select city to simulate", city_list_sim, index=default_idx)

    sim_row     = df[df["city"] == sim_city].iloc[0]
    base_acc    = int(sim_row["accidents_2022"])
    base_dth    = int(sim_row["deaths_2022"])
    base_inj    = int(sim_row["injured_2022"])
    base_score  = sim_row["city_risk_score"]

    st.markdown('<div class="section-header">Intervention Controls</div>', unsafe_allow_html=True)

    sc1, sc2 = st.columns(2)
    with sc1:
        acc_reduction = st.slider("Accident Reduction (%)",  0, 80, 0, 5,
                                  help="Simulates better road safety enforcement")
        dth_reduction = st.slider("Death Rate Reduction (%)", 0, 80, 0, 5,
                                  help="Simulates better emergency response")
    with sc2:
        inj_reduction = st.slider("Injury Rate Reduction (%)", 0, 80, 0, 5,
                                  help="Simulates better vehicle safety")
        temp_change   = st.slider("Temperature Change (°C)",  -10, 10, 0, 1,
                                  help="Simulates seasonal weather change")

    sim_acc = int(base_acc * (1 - acc_reduction / 100))
    sim_dth = int(base_dth * (1 - dth_reduction / 100))
    sim_inj = int(base_inj * (1 - inj_reduction / 100))
    base_temp = float(sim_row["temperature_c"]) if pd.notna(sim_row.get("temperature_c")) else 28.0
    sim_temp  = base_temp + temp_change

    if models["loaded"]:
        def predict_score(acc, dth, inj, temp):
            dr  = dth / acc if acc > 0 else 0
            ir  = inj / acc if acc > 0 else 0
            dtr = dth / inj if inj > 0 else 0
            inp = {
                "accidents_2022":          acc,
                "deaths_2022":             dth,
                "injured_2022":            inj,
                "death_rate":              dr,
                "injury_rate":             ir,
                "deaths_to_injured_ratio": dtr,
                "log_accidents":           np.log1p(acc),
                "log_deaths":              np.log1p(dth),
                "temperature_c":           temp,
                "humidity_pct":            float(sim_row.get("humidity_pct", 60) or 60),
                "wind_speed_ms":           float(sim_row.get("wind_speed_ms", 3) or 3),
                "feels_like_c":            temp - 2,
                "weather_encoded":         0,
                "is_high_weather_risk":    0,
                "is_dbscan_hotspot":       1 if sim_row["dbscan_cluster"] == -1 else 0,
                "kmeans_cluster":          int(sim_row["kmeans_cluster"]),
            }
            feats = models["features"]
            X_i   = pd.DataFrame([{f: inp.get(f, 0) for f in feats}])
            X_imp = pd.DataFrame(models["imputer"].transform(X_i), columns=feats)
            X_sc  = pd.DataFrame(models["scaler"].transform(X_imp), columns=feats)
            score = float(np.clip(models["scorer"].predict(X_sc)[0], 0, 100))
            label = models["encoder"].inverse_transform(models["classifier"].predict(X_sc))[0]
            return score, label

        sim_score, sim_label = predict_score(sim_acc, sim_dth, sim_inj, sim_temp)
        score_change = sim_score - base_score

        st.markdown("<br>", unsafe_allow_html=True)
        rc1, rc2, rc3 = st.columns(3)

        base_color = get_risk_color(base_score)
        sim_color  = get_risk_color(sim_score)
        chg_color  = "#10b981" if score_change < 0 else "#ef4444"
        chg_icon   = "↓" if score_change < 0 else "↑"

        with rc1:
            st.markdown(f"""<div class="metric-card" style="border-top:3px solid {base_color};">
                <div class="metric-label">Current Risk Score</div>
                <div class="metric-value" style="color:{base_color};">{base_score:.1f}</div>
                <div class="metric-sub">{sim_row['risk_score_label']} Risk · Baseline</div>
            </div>""", unsafe_allow_html=True)
        with rc2:
            st.markdown(f"""<div class="metric-card" style="border-top:3px solid {sim_color};">
                <div class="metric-label">Simulated Risk Score</div>
                <div class="metric-value" style="color:{sim_color};">{sim_score:.1f}</div>
                <div class="metric-sub">{sim_label} Risk · After intervention</div>
            </div>""", unsafe_allow_html=True)
        with rc3:
            st.markdown(f"""<div class="metric-card" style="border-top:3px solid {chg_color};">
                <div class="metric-label">Risk Score Change</div>
                <div class="metric-value" style="color:{chg_color};">{chg_icon}{abs(score_change):.1f}</div>
                <div class="metric-sub">{"Improvement" if score_change < 0 else "Worsening"}</div>
            </div>""", unsafe_allow_html=True)

        # Before / After comparison chart
        st.markdown('<div class="section-header">Before vs After — Full Breakdown</div>', unsafe_allow_html=True)

        categories = ["Accidents", "Deaths", "Injured"]
        before_vals = [base_acc, base_dth, base_inj]
        after_vals  = [sim_acc,  sim_dth,  sim_inj]

        fig_sim = go.Figure()
        fig_sim.add_trace(go.Bar(name="Before", x=categories, y=before_vals,
                                 marker_color="#1e2847", text=before_vals,
                                 textposition="outside", textfont=dict(color="#9ca3af")))
        fig_sim.add_trace(go.Bar(name="After Intervention", x=categories, y=after_vals,
                                 marker_color="#2563eb", text=after_vals,
                                 textposition="outside", textfont=dict(color="#9ca3af")))
        fig_sim.update_layout(
            barmode="group",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            xaxis=dict(gridcolor="#1e2847", color="#6b7280"),
            yaxis=dict(gridcolor="#1e2847", color="#6b7280"),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
            height=340,
            margin=dict(l=0, r=0, t=10, b=10)
        )
        st.plotly_chart(fig_sim, use_container_width=True)

        # Scenario sweep — show risk score at multiple reduction levels
        st.markdown('<div class="section-header">Scenario Sweep — Risk Score vs Accident Reduction</div>', unsafe_allow_html=True)
        reductions = list(range(0, 85, 5))
        sweep_scores = []
        for r in reductions:
            a = int(base_acc * (1 - r / 100))
            d = int(base_dth * (1 - r / 100))
            i = int(base_inj * (1 - r / 100))
            s, _ = predict_score(a, d, i, base_temp)
            sweep_scores.append(s)

        fig_sweep = go.Figure()
        fig_sweep.add_trace(go.Scatter(
            x=reductions, y=sweep_scores,
            mode="lines+markers",
            line=dict(color="#3b82f6", width=2.5),
            marker=dict(color="#60a5fa", size=7),
            fill="tozeroy",
            fillcolor="rgba(59,130,246,0.08)",
            name="Risk Score"
        ))
        fig_sweep.add_hline(y=75, line_dash="dash", line_color="#ef4444", annotation_text="Extreme threshold")
        fig_sweep.add_hline(y=50, line_dash="dash", line_color="#f59e0b", annotation_text="High threshold")
        fig_sweep.add_hline(y=25, line_dash="dash", line_color="#3b82f6", annotation_text="Medium threshold")
        fig_sweep.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af", family="Inter"),
            xaxis=dict(title="Accident Reduction (%)", gridcolor="#1e2847", color="#6b7280"),
            yaxis=dict(title="Risk Score", gridcolor="#1e2847", color="#6b7280", range=[0, 100]),
            height=340,
            margin=dict(l=0, r=0, t=10, b=10),
            showlegend=False
        )
        st.plotly_chart(fig_sweep, use_container_width=True)
        st.caption(f"Sweep shows how {sim_city}'s risk score changes as accidents are progressively reduced from 0% to 80%.")

    else:
        st.error("Models not loaded. Check saved_models/ folder.")
