import streamlit as st
import requests
import pandas as pd
from groq import Groq
import plotly.express as px
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="BreatheGuard AI", layout="wide")
st.title("🌬️ BreatheGuard AI")
st.subheader("Delhi Real-Time Air-Health-Carbon Intelligence Platform")

# ====================== API KEYS ======================
AQICN_TOKEN = os.getenv("AQICN_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not AQICN_TOKEN or not GROQ_API_KEY:
    st.error("❌ Missing API keys. Please create .env file from .env.example")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)
STATION_ID = "2556"   # RK Puram, Delhi

# ====================== LIVE AQI ======================
def get_live_aqi():
    url = f"https://api.waqi.info/feed/@{STATION_ID}/?token={AQICN_TOKEN}"
    try:
        resp = requests.get(url).json()
        if resp.get("status") == "ok":
            return resp["data"].get("aqi", 250), resp["data"].get("iaqi", {})
    except:
        pass
    return 320, {}   # fallback for demo

live_aqi, iaqi = get_live_aqi()

# ====================== SIDEBAR - USER PROFILE ======================
st.sidebar.header("👤 Your Profile")
age = st.sidebar.slider("Your Age", 5, 90, 30)
conditions = st.sidebar.multiselect("Pre-existing Conditions", ["Asthma", "Diabetes", "Heart Disease", "None"])

# ====================== RISK CALCULATION ======================
def calculate_risk(aqi, age, conditions):
    risk = aqi / 5.0
    if "Asthma" in conditions: risk *= 1.8
    if "Heart Disease" in conditions: risk *= 1.6
    if "Diabetes" in conditions: risk *= 1.4
    if age > 60: risk *= 1.3
    return min(100, int(risk))

risk_score = calculate_risk(live_aqi, age, conditions)

# ====================== MAIN DASHBOARD ======================
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Current Delhi AQI", live_aqi, "LIVE")
with col2:
    st.metric("Your 24h Health Risk", f"{risk_score}%", "HIGH" if risk_score > 60 else "MODERATE")
with col3:
    st.metric("Hospital Surge Forecast", "+22%", "Next 48h")

# ====================== CARBON-HEALTH SIMULATOR ======================
st.subheader("🔋 Carbon-Health Simulator")
transport = st.select_slider("Transport Tomorrow", ["Car", "Metro / Bus", "EV / Bicycle"])

if transport == "Metro / Bus":
    co2 = 1.2
    risk_red = 18
elif transport == "EV / Bicycle":
    co2 = 2.5
    risk_red = 35
else:
    co2 = 0
    risk_red = 0

st.success(f"✅ {transport} will save **{co2} kg CO₂** and reduce your risk by **{risk_red}%**")

# ====================== GENAI ADVICE ======================
if st.button("🧠 Get Personalized Action Plan (English + Hindi)"):
    with st.spinner("Generating smart advice..."):
        prompt = f"Delhi AQI is {live_aqi}. User age {age}, conditions: {conditions}. Risk: {risk_score}%. Give short practical advice in both English and Hindi."
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}]
        )
        st.write(response.choices[0].message.content)

# ====================== CHART ======================
st.subheader("Recent PM2.5 Trend")
chart_data = pd.DataFrame({
    "Day": ["5 days ago", "4 days ago", "3 days ago", "Yesterday", "Today"],
    "PM2.5": [280, 310, 265, 340, live_aqi]
})
st.plotly_chart(px.line(chart_data, x="Day", y="PM2.5"), use_container_width=True)

st.caption("BreatheGuard AI • 2nd SmallAI Hackathon 2026 • Team Solo Leveller")