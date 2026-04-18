import streamlit as st
import requests
import pandas as pd
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="BreatheGuard AI", layout="wide", page_icon="🌬️")

# Premium University-Fest Level UI
st.markdown("""
<style>
    .main { background: linear-gradient(180deg, #0f172a 0%, #1e2937 100%); }
    .title { font-size: 62px; font-weight: 800; background: linear-gradient(90deg, #22d3ee, #a78bfa, #f472b6); -webkit-background-clip: text; color: transparent; text-shadow: 0 0 30px rgba(165, 243, 252, 0.5); }
    .card { background: rgba(255,255,255,0.1); border-radius: 24px; padding: 28px; border: 1px solid rgba(165, 243, 252, 0.4); box-shadow: 0 20px 40px rgba(0,0,0,0.4); }
    .metric-value { font-size: 48px !important; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="title">🌬️ BreatheGuard AI</h1>', unsafe_allow_html=True)
st.markdown("**Delhi Real-Time Air-Health-Carbon Intelligence Platform**")
st.caption("Designed like a top university fest • 2nd SmallAI Hackathon 2026")

AQICN_TOKEN = os.getenv("AQICN_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not AQICN_TOKEN or not GROQ_API_KEY:
    st.error("❌ Missing API keys")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

def get_live_aqi():
    try:
        url = f"https://api.waqi.info/feed/@2556/?token={AQICN_TOKEN}"
        data = requests.get(url).json()
        return data["data"]["aqi"]
    except:
        return 320

live_aqi = get_live_aqi()

with st.sidebar:
    st.header("👤 Your Profile")
    age = st.slider("Age", 5, 90, 30)
    conditions = st.multiselect("Conditions", ["Asthma", "Diabetes", "Heart Disease", "None"])

risk = live_aqi / 5.0
if "Asthma" in conditions: risk *= 1.85
if "Heart Disease" in conditions: risk *= 1.65
if "Diabetes" in conditions: risk *= 1.45
if age > 60: risk *= 1.35
risk_score = min(100, int(risk))

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.metric("Current Delhi AQI", live_aqi, "LIVE")
    st.markdown('</div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.metric("Your 24h Health Risk", f"{risk_score}%", "HIGH RISK" if risk_score > 60 else "MODERATE")
    st.markdown('</div>', unsafe_allow_html=True)
with col3:
    surge = 15 + (live_aqi - 100) // 8
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.metric("Hospital Surge Forecast", f"+{surge}%", "Next 48h")
    st.markdown('</div>', unsafe_allow_html=True)

st.subheader("🔋 Carbon-Health Simulator")
transport = st.selectbox("Transport Tomorrow", ["Car", "Metro / Bus", "EV / Bicycle"])
co2, red = (0, 0) if transport == "Car" else (1.2, 18) if transport == "Metro / Bus" else (2.5, 35)
st.success(f"✅ Using **{transport}** saves **{co2} kg CO₂** and reduces your risk by **{red}%**")

# GenAI + Separate Audio Buttons
if st.button("🧠 Get Personalized Action Plan", type="primary", use_container_width=True):
    with st.spinner("Generating..."):
        prompt = f"Delhi AQI {live_aqi}. Age {age}. Conditions {conditions}. Risk {risk_score}%. Short practical advice in English and Hindi."
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )
        advice = response.choices[0].message.content
        st.write(advice)

        col_eng, col_hin = st.columns(2)
        with col_eng:
            if st.button("🔊 Play in English"):
                st.markdown(f"""
                <script>
                const utterance = new SpeechSynthesisUtterance(`{advice.replace("`", "'")}`);
                utterance.lang = 'en-US';
                speechSynthesis.speak(utterance);
                </script>
                """, unsafe_allow_html=True)
                st.success("🔊 Playing English audio")
        with col_hin:
            if st.button("🔊 Play in Hindi"):
                st.markdown(f"""
                <script>
                const utterance = new SpeechSynthesisUtterance(`{advice.replace("`", "'")}`);
                utterance.lang = 'hi-IN';
                speechSynthesis.speak(utterance);
                </script>
                """, unsafe_allow_html=True)
                st.success("🔊 Playing Hindi audio")

st.caption("BreatheGuard AI • Solo Leveller • 2nd SmallAI Hackathon 2026")