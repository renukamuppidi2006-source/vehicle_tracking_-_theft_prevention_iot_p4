import streamlit as st
import pandas as pd
import pydeck as pdk
import plotly.express as px
import numpy as np
import os
from streamlit_autorefresh import st_autorefresh

# =========================
# CONFIG
# =========================
st.set_page_config(
    page_title="🚗 Fleet AI Tracking System",
    layout="wide",
    page_icon="🚗"
)

st_autorefresh(interval=3000, key="refresh")

# =========================
# LOAD DATA
# =========================
FILE = "data/gps_log.csv"

if not os.path.exists(FILE):
    st.error("❌ gps_log.csv not found inside data folder")
    st.stop()

df = pd.read_csv(FILE)
df = df.sort_values("Timestamp").reset_index(drop=True)

# CLEAN DATA
for col in ["Latitude", "Longitude", "Speed", "Fuel"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna()

if df.empty:
    st.warning("No valid GPS data")
    st.stop()

# =========================
# CURRENT VALUES
# =========================
latest = df.iloc[-1]

lat = float(latest["Latitude"])
lon = float(latest["Longitude"])
speed = float(latest["Speed"])
fuel = float(latest["Fuel"])

# =========================
# 🧠 AI THEFT DETECTION
# =========================
def calculate_risk(df, speed, fuel):
    risk = 0

    # speed anomaly
    if speed > 80:
        risk += 40
    elif speed > 50:
        risk += 20

    # fuel risk
    if fuel < 20:
        risk += 30
    elif fuel < 40:
        risk += 10

    # behavior pattern
    risk += min(df["Speed"].std() * 1.5, 20)

    # sudden spike detection
    if len(df) > 2:
        spike = abs(df["Speed"].iloc[-1] - df["Speed"].iloc[-2])
        if spike > 30:
            risk += 15

    return round(min(risk, 100), 2)


def get_status(risk, speed, fuel):
    if risk >= 75:
        return "🚨 THEFT ALERT"
    elif risk >= 50:
        return "⚠ SUSPICIOUS ACTIVITY"
    elif fuel < 20:
        return "⛽ LOW FUEL WARNING"
    elif speed > 80:
        return "🚗 OVER SPEED"
    else:
        return "✅ NORMAL"

risk = calculate_risk(df, speed, fuel)
status = get_status(risk, speed, fuel)

# =========================
# UI HEADER
# =========================
st.title("🏆 Fleet AI Vehicle Tracking System")
st.markdown("### 🚗 Live GPS + AI Theft Detection + Route Monitoring")

# =========================
# KPI METRICS
# =========================
c1, c2, c3 = st.columns(3)
c1.metric("🚀 Speed", f"{speed} km/h")
c2.metric("⛽ Fuel", f"{fuel}%")
c3.metric("🧠 Risk Score", f"{risk}%")

# =========================
# STATUS PANEL
# =========================
st.subheader("🚦 Vehicle Status")

if "THEFT" in status:
    st.error(status)
elif "SUSPICIOUS" in status:
    st.warning(status)
elif "LOW FUEL" in status:
    st.warning(status)
else:
    st.success(status)

# =========================
# ROUTE DATA
# =========================
route = df[["Longitude", "Latitude"]].values.tolist()

# =========================
# VEHICLE ICON (PIN)
# =========================
vehicle_layer = pdk.Layer(
    "IconLayer",
    data=pd.DataFrame([{
        "lat": lat,
        "lon": lon,
        "icon_data": {
            "url": "https://cdn-icons-png.flaticon.com/512/684/684908.png",
            "width": 128,
            "height": 128,
            "anchorY": 128
        }
    }]),
    get_icon="icon_data",
    get_position='[lon, lat]',
    get_size=5,
    size_scale=15
)

# =========================
# ROUTE LINE
# =========================
route_layer = pdk.Layer(
    "PathLayer",
    data=[{"path": route}],
    get_path="path",
    get_width=5,
    get_color=[0, 150, 255]
)

# =========================
# MAP VIEW
# =========================
view_state = pdk.ViewState(
    latitude=lat,
    longitude=lon,
    zoom=15,
    pitch=45
)

# =========================
# MAP
# =========================
st.subheader("📍 Live Tracking Map")

st.pydeck_chart(pdk.Deck(
    layers=[route_layer, vehicle_layer],
    initial_view_state=view_state
))

# =========================
# CHARTS
# =========================
st.subheader("📊 Analytics")

st.plotly_chart(
    px.line(df, x="Timestamp", y="Speed", title="Speed Trend"),
    use_container_width=True
)

st.plotly_chart(
    px.line(df, x="Timestamp", y="Fuel", title="Fuel Trend"),
    use_container_width=True
)

if "TheftRisk" in df.columns:
    st.plotly_chart(
        px.line(df, x="Timestamp", y="TheftRisk", title="Risk Trend"),
        use_container_width=True
    )

# =========================
# TABLE
# =========================
st.subheader("📋 Live Data")
st.dataframe(df.tail(20), use_container_width=True)

# =========================
# DOWNLOAD
# =========================
st.download_button(
    "⬇ Download Report",
    df.to_csv(index=False),
    file_name="fleet_report.csv",
    mime="text/csv"
)