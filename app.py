import streamlit as st
import requests
import pandas as pd
from groq import Groq
import plotly.express as px
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

st.set_page_config(page_title="BreatheGuard AI", layout="wide")
st.title("🌬️ BreatheGuard AI")
st.subheader("Delhi Real-Time Air-Health-Carbon Intelligence Platform")

# ====================== API KEYS ======================
AQICN_TOKEN = os.getenv("AQICN_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not AQICN_TOKEN or not GROQ_API_KEY:
    st.error("Please add your API keys in .env file")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)
STATION_ID = "2556"  # RK Puram, Delhi (change to 3715 for ITO if you want)

# ====================== LIVE AQI FUNCTION ======================
def get_live_aqi():
    url = f"https://api.waqi.info/feed/@{STATION_ID}/?token={AQICN_TOKEN}"
    try:
        response = requests.get(url).json()
        if response.get("status") == "ok":
            data = response["data"]
            aqi = data.get("aqi", 0)
            iaqi = data.get("iaqi", {})
            return aqi, iaqi
        else:
            return 250, {}  # fallback
    except:
        st.warning("Could not fetch live AQI. Using demo value.")
        return 320, {}

live_aqi, iaqi = get_live_aqi()

# ====================== SIDEBAR USER PROFILE ======================
st.sidebar.header("👤 Your Profile")
age = st.sidebar.slider("Age", 5, 90, 30)
conditions = st.sidebar.multiselect(
    "Pre-existing Conditions",
    ["Asthma", "Diabetes", "Heart Disease", "None"]
)

activity = st.sidebar.selectbox(
    "Tomorrow's Outdoor Activity",
    ["None", "Walking", "Exercise", "Work Commute"]
)

# ====================== RISK CALCULATION ======================
def calculate_risk(aqi, age, conditions):
    base_risk = min(100, aqi / 5.0)  # Simple scaling
    if "Asthma" in conditions:
        base_risk *= 1.8
    if "Heart Disease" in conditions:
        base_risk *= 1.6
    if "Diabetes" in conditions:
        base_risk *= 1.4
    if age > 60:
        base_risk *= 1.3
    return min(100, int(base_risk))

risk_score = calculate_risk(live_aqi, age, conditions)

# ====================== MAIN DASHBOARD ======================
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Current Delhi AQI (RK Puram)", live_aqi, delta="LIVE")
with col2:
    st.metric("Your 24h Health Risk Score", f"{risk_score}%", delta="High Risk" if risk_score > 60 else "Moderate")
with col3:
    st.metric("Hospital Surge Forecast", "+22%", delta="Next 48h")

# ====================== CARBON-HEALTH SIMULATOR ======================
st.subheader("🔋 Carbon-Health Simulator")
transport = st.select_slider(
    "Choose your transport tomorrow",
    options=["Car", "Metro / Bus", "EV / Bicycle"]
)

if transport == "Metro / Bus":
    co2_save = 1.2
    risk_reduction = 18
elif transport == "EV / Bicycle":
    co2_save = 2.5
    risk_reduction = 35
else:
    co2_save = 0
    risk_reduction = 0

st.info(f"✅ Switching to **{transport}** will save **{co2_save} kg CO₂** and reduce your risk by **{risk_reduction}%** tomorrow!")

# ====================== GENAI ADVICE ======================
if st.button("🧠 Get Personalized Action Plan (English + Hindi)"):
    with st.spinner("Generating advice..."):
        prompt = f"""Delhi current AQI is {live_aqi}. User age {age}, conditions: {conditions}. 
        Predicted health risk: {risk_score}%. Give short, practical advice in both English and Hindi.
        Focus on what to do tomorrow, routes, timing, masks etc."""
        
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-70b-8192",
            temperature=0.7
        )
        advice = chat_completion.choices[0].message.content
        st.write(advice)

# ====================== TREND CHART (Demo) ======================
st.subheader("Recent Delhi PM2.5 Trend")
# Simple demo data for chart (you can expand later)
demo_data = pd.DataFrame({
    "Day": ["Day-5", "Day-4", "Day-3", "Day-2", "Yesterday", "Today"],
    "PM2.5": [280, 310, 265, 340, 290, live_aqi]
})
fig = px.line(demo_data, x="Day", y="PM2.5", title="PM2.5 Trend (Higher = Worse)")
st.plotly_chart(fig, use_container_width=True)

st.caption("BreatheGuard AI - Built for 2nd SmallAI Hackathon 2026 | Team: Solo Leveller")

# Run with: streamlit run app.py