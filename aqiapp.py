import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import time

# -----------------------------------------------------
# PAGE CONFIG (MUST BE FIRST STREAMLIT COMMAND)
# -----------------------------------------------------
st.set_page_config(
    page_title="Smart Aware Air Quality System",
    layout="wide",
    page_icon="🌍"
)

# -----------------------------------------------------
# SESSION STATE INITIALIZATION (CRITICAL)
# -----------------------------------------------------
if "data" not in st.session_state:
    st.session_state.data = None

if "data_updated" not in st.session_state:
    st.session_state.data_updated = False

if "last_uploaded_filename" not in st.session_state:
    st.session_state.last_uploaded_filename = None

# -----------------------------------------------------
# GLOBAL CSS (INJECT ONCE)
# -----------------------------------------------------
st.markdown("""
<style>
#earth-overlay {
    position: fixed;
    inset: 0;
    z-index: 999999;
    background: radial-gradient(circle at top, #0f172a, #020617);
    display: flex;
    justify-content: center;
    align-items: center;
}

.earth {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
}

.earth-loader {
    --watercolor: #3f51d9;
    --landcolor: #9be24f;
    width: 9em;
    height: 9em;
    border-radius: 50%;
    position: relative;
    overflow: hidden;
    background: radial-gradient(circle at 30% 30%, #6a78ff, var(--watercolor));
    box-shadow:
        inset 0.45em 0.45em rgba(255,255,255,0.22),
        inset -0.6em -0.6em rgba(0,0,0,0.42),
        0 0 22px rgba(79,112,255,0.4);
}

.earth-loader svg {
    position: absolute;
    width: 9.2em;
    opacity: 0.9;
    animation: spin 4s linear infinite;
}

@keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

.earth p {
    color: white;
    font-size: 1.2rem;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------
# FULLSCREEN LOADER
# -----------------------------------------------------
def fullscreen_earth_loader(text="Loading…"):
    st.markdown(f"""
    <div id="earth-overlay">
        <div class="earth">
            <div class="earth-loader">
                <svg viewBox="0 0 200 200">
                    <path fill="#9be24f"
                        d="M100 35 C138 38,162 68,158 105
                           C154 142,120 160,100 156
                           C62 152,38 125,42 100
                           C46 70,70 40,100 35Z"/>
                </svg>
            </div>
            <p>{text}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------------------------------
# DEFAULT DATA
# -----------------------------------------------------
def default_data():
    return pd.DataFrame({
        "City": ["Hyderabad"] * 7,
        "Date": pd.date_range("2024-01-01", periods=7),
        "AQI": [45, 52, 68, 90, 110, 95, 80],
        "AQI_Bucket": [
            "Good", "Moderate", "Moderate",
            "Satisfactory", "Poor", "Satisfactory", "Moderate"
        ],
        "PM2.5": [20, 30, 40, 55, 70, 60, 50],
        "PM10": [40, 60, 80, 100, 130, 110, 90],
        "NO2": [15, 18, 22, 30, 35, 28, 25],
        "SO2": [10, 12, 15, 18, 22, 20, 17]
    })

if st.session_state.data is None:
    st.session_state.data = default_data()

# -----------------------------------------------------
# SIDEBAR – ADMIN
# -----------------------------------------------------
st.sidebar.title("🎛️ Controls")
admin_mode = st.sidebar.checkbox("🔐 Admin Mode")

if admin_mode:
    st.sidebar.success("Admin Mode Active")

    uploaded_file = st.sidebar.file_uploader(
        "Upload AQI CSV",
        type=["csv"]
    )

    # 🔁 Detect NEW file upload
    if uploaded_file and uploaded_file.name != st.session_state.last_uploaded_filename:
        st.session_state.data_updated = False
        st.session_state.last_uploaded_filename = uploaded_file.name

    # ✅ Run loader ONCE per upload
    if uploaded_file and not st.session_state.data_updated:
        st.session_state.data_updated = True

        loader = st.empty()
        with loader:
            fullscreen_earth_loader("Updating AQI Data…")

        time.sleep(2)

        df_uploaded = pd.read_csv(uploaded_file)
        df_uploaded["Date"] = pd.to_datetime(df_uploaded["Date"])
        st.session_state.data = df_uploaded

        loader.empty()
        st.success("✅ AQI data updated successfully")

st.sidebar.markdown("---")

# -----------------------------------------------------
# DATA
# -----------------------------------------------------
df = st.session_state.data
city = st.selectbox("📍 Select City", df["City"].unique())
city_df = df[df["City"] == city].sort_values("Date")

latest = city_df.iloc[-1]
current_aqi = int(latest["AQI"])
aqi_bucket = latest["AQI_Bucket"]

# -----------------------------------------------------
# AQI STATUS
# -----------------------------------------------------
def aqi_status(aqi):
    if aqi <= 50:
        return "Good 😊", "#00e400"
    elif aqi <= 100:
        return "Moderate 😐", "#ffff00"
    elif aqi <= 150:
        return "Unhealthy 😷", "#ff7e00"
    elif aqi <= 200:
        return "Very Unhealthy 😨", "#ff0000"
    else:
        return "Hazardous ☠️", "#7e0023"

status_text, status_color = aqi_status(current_aqi)

# -----------------------------------------------------
# HEADER
# -----------------------------------------------------
st.markdown("""
<h1 style="text-align:center;">🌍 Smart Aware Air Quality System</h1>
<p style="text-align:center;color:gray;">Real-Time Air Quality Monitoring Dashboard</p>
""", unsafe_allow_html=True)

# -----------------------------------------------------
# ALERTS
# -----------------------------------------------------
if current_aqi >= 150:
    st.error("🚨 Severe Air Pollution! Stay indoors.")
elif current_aqi >= 80:
    st.warning("⚠️ Air quality unhealthy for sensitive groups.")
else:
    st.success("✅ Air quality is safe.")

# -----------------------------------------------------
# DASHBOARD
# -----------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=current_aqi,
        title={"text": status_text},
        gauge={"axis": {"range": [0, 500]}, "bar": {"color": status_color}}
    ))
    st.plotly_chart(fig_gauge, use_container_width=True)

with col2:
    fig_line = px.line(city_df, x="Date", y="AQI", markers=True)
    st.plotly_chart(fig_line, use_container_width=True)

# -----------------------------------------------------
# POLLUTANTS
# -----------------------------------------------------
st.subheader("🧪 Pollutant Concentration Trends")
fig_pollutants = px.line(
    city_df,
    x="Date",
    y=["PM2.5", "PM10", "NO2", "SO2"],
    labels={"value": "µg/m³"}
)
st.plotly_chart(fig_pollutants, use_container_width=True)

# -----------------------------------------------------
# FOOTER
# -----------------------------------------------------
st.markdown("---")
st.markdown("""
<div style="text-align:center;color:gray;">
🌍 Smart Aware Air Quality System<br>
Last Updated: Just now 🔄
</div>
""", unsafe_allow_html=True)
