import streamlit as st
import plotly.graph_objects as go
import random
import os
import tempfile
from pathlib import Path
from datetime import datetime
from engine.detector import analyze_message
from backend.url_checker import analyze_url
from history_db import init_db, save_scan, get_scans
from engine.multilingual_detector import analyze_multilingual_message
from engine.screenshot_ocr import analyze_screenshot
from engine.emergency_response import get_emergency_response
init_db()

st.set_page_config(page_title="SENTINEL AI | SOC", page_icon="🛡️", layout="wide")
# SENTINEL AI - Scan History Storage
if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

# ------------------ THEME ------------------
st.markdown("""
<style>
.stApp {
    background: #030914;
    color: #dce9f7;
}
.block-container {
    max-width: 1600px;
    padding: 0.8rem 1rem 1rem;
}
header, footer, #MainMenu {visibility: hidden;}
h1,h2,h3,h4,p {margin-top: 0.15rem;}
[data-testid="stMetric"] {
    background: #071321;
    border: 1px solid #16314b;
    border-radius: 12px;
    padding: 10px 14px;
}
[data-testid="stMetricLabel"] {color: #88a5c4 !important;}
[data-testid="stMetricValue"] {color: #eaf6ff !important;}
div.stButton > button {
    background: #071526;
    border: 1px solid #163653;
    color: #b9cde3;
    border-radius: 8px;
    height: 34px;
    font-size: 12px;
    transition: all .2s ease;
}
div.stButton > button:hover {
    color: #55d9ff;
    border-color: #1aa5d4;
    box-shadow: 0 0 12px #00bfff22;
}
.panel {
    background: linear-gradient(160deg, #081626, #06111e);
    border: 1px solid #16314b;
    border-radius: 12px;
    padding: 13px;
    margin-bottom: 10px;
    animation: fadein .5s ease;
}
.panel-title {
    color: #e5f3ff;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: .6px;
}
.panel-sub {
    color: #7f9bb9;
    font-size: 10px;
}
.cyan {color: #50d7ff;}
.green {color: #2be0a7;}
.red {color: #ff526d;}
.amber {color: #ffb84d;}
@keyframes fadein {
    from {opacity: 0; transform: translateY(6px);}
    to {opacity: 1; transform: translateY(0);}
}
@keyframes pulse {
    0%,100% {box-shadow: 0 0 12px #00c8ff22;}
    50% {box-shadow: 0 0 28px #00c8ff77;}
}
@keyframes scanline {
    0% {top: 5%;}
    100% {top: 95%;}
}
@keyframes rotate {
    from {transform: rotate(0deg);}
    to {transform: rotate(360deg);}
}
div[data-testid="stTextArea"] textarea {
    background: #071321;
    color: #e4f4ff;
    border: 1px solid #1b4562;
    border-radius: 10px;
}
hr {border-color: #16314b;}
</style>
""", unsafe_allow_html=True)

# ------------------ NAVIGATION ------------------
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "DASHBOARD"

nav = ["DASHBOARD", "THREATS", "ENDPOINTS", "CLOUD", "NETWORK",
        "INTELLIGENCE", "REPORTS", "SETTINGS"]

nav_cols = st.columns(len(nav))
for i, name in enumerate(nav):
    with nav_cols[i]:
        if st.button(name, key=f"nav_{name}", use_container_width=True):
            st.session_state.active_tab = name

# ------------------ HEADER ------------------
st.markdown("""
<div style="display:flex;align-items:center;gap:12px;
padding:10px 8px 16px;border-bottom:1px solid #16314b;">
<div style="font-size:35px;">🛡️</div>
<div>
<div style="font-size:24px;font-weight:900;letter-spacing:1px;color:#eaf6ff;">
SENTINEL AI</div>
<div style="font-size:11px;color:#76a3c8;">Cyber Threat Intelligence & Protection</div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="text-align:right;font-size:11px;color:#7793b2;">
🔔 &nbsp; ● SYSTEM ONLINE &nbsp; | &nbsp; DEMO MODE
</div>
""", unsafe_allow_html=True)

if st.session_state.active_tab != "DASHBOARD":
    st.info(f"{st.session_state.active_tab} module selected — dashboard prototype navigation.")
    st.session_state.active_tab = "DASHBOARD"

# ------------------ CHART HELPERS ------------------
def chart_style(fig, height=150):
    fig.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=5, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8ca8c7", size=9),
        showlegend=False
    )
    return fig

# ------------------ MAIN TOP ROW ------------------
left, center, right = st.columns([1.05, 2.15, 1.12], gap="small")

# LEFT: THREAT OVERVIEW
with left:
    st.markdown("""
    <div class="panel">
    <div class="panel-title">THREAT OVERVIEW</div>
    <div class="panel-sub">Real-time summary · Demo data</div>
    """, unsafe_allow_html=True)

    spark = go.Figure()
    spark.add_trace(go.Scatter(
        x=list(range(20)),
        y=[random.randint(10,30) for _ in range(20)],
        mode="lines",
        line=dict(color="#ff3f62", width=1.5),
        fill="tozeroy",
        fillcolor="rgba(255,55,90,.07)"
    ))
    spark.update_xaxes(visible=False)
    spark.update_yaxes(visible=False)
    st.plotly_chart(chart_style(spark, 60), use_container_width=True,
                   config={"displayModeBar": False})

    st.markdown("""
    <div style="display:flex;justify-content:space-between;font-size:9px;color:#7994b0;">
    <span>TOTAL THREATS</span><span>HIGH</span><span>MEDIUM</span><span>LOW</span>
    </div>
    <div style="display:flex;justify-content:space-between;font-size:17px;font-weight:bold;color:#e8f5ff;">
    <span>24,387</span><span>1,934</span><span>4,837</span><span>17,616</span>
    </div>
    <div style="display:flex;justify-content:space-between;font-size:9px;">
    <span class="red">▲ 12.4%</span><span class="red">▲ 4.5%</span>
    <span class="amber">▲ 2.1%</span><span class="green">▼ 1.1%</span>
    </div>
    </div>
    """, unsafe_allow_html=True)

    # Active threats donut
    st.markdown("""
    <div class="panel">
    <div class="panel-title">ACTIVE THREATS</div>
    <div class="panel-sub">By severity · Demo data</div>
    """, unsafe_allow_html=True)

    donut = go.Figure(go.Pie(
        labels=["Critical", "High", "Medium", "Low"],
        values=[428, 1934, 4387, 17638],
        hole=.68,
        marker=dict(colors=["#ff365d", "#ff8b3d", "#ffca50", "#28d6a0"]),
        textinfo="none"
    ))
    donut.update_layout(
        annotations=[dict(text="24,387<br><span style='font-size:9px'>TOTAL</span>",
                          x=.5, y=.5, showarrow=False,
                          font=dict(size=13, color="#eaf6ff"))]
    )
    st.plotly_chart(chart_style(donut, 160), use_container_width=True,
                   config={"displayModeBar": False})
    st.markdown("""
    <div style="font-size:10px;line-height:1.8;">
    <span class="red">● Critical &nbsp; 428</span><br>
    <span style="color:#ff8b3d">● High &nbsp; 1,934</span><br>
    <span class="amber">● Medium &nbsp; 4,387</span><br>
    <span class="green">● Low &nbsp; 17,638</span>
    </div></div>
    """, unsafe_allow_html=True)

# CENTER: GLOBAL MAP + SHIELD CORE
with center:
    st.markdown("""
    <div class="panel">
    <div class="panel-title">GLOBAL THREAT MAP</div>
    <div class="panel-sub">Network activity visualization · Illustrative</div>
    """, unsafe_allow_html=True)

    # Decorative map-style visualization
    st.markdown("""
    <div style="height:270px;position:relative;overflow:hidden;border-radius:10px;
    background:
    radial-gradient(ellipse at 20% 45%,#0a3452 0%,transparent 30%),
    radial-gradient(ellipse at 75% 40%,#0b2d49 0%,transparent 33%),
    radial-gradient(ellipse at 55% 70%,#0b2a44 0%,transparent 25%),
    #04101c;border:1px solid #102b45;">
    <div style="position:absolute;inset:0;opacity:.22;
    background-image:linear-gradient(#126087 1px,transparent 1px),
    linear-gradient(90deg,#126087 1px,transparent 1px);
    background-size:25px 25px;"></div>
    <div style="position:absolute;top:25%;left:20%;color:#1a648c;font-size:42px;">〰</div>
    <div style="position:absolute;top:32%;left:55%;color:#1a648c;font-size:46px;">〰</div>
    <div style="position:absolute;top:58%;left:33%;color:#1a648c;font-size:38px;">〰</div>
    <div style="position:absolute;top:65%;left:72%;color:#1a648c;font-size:36px;">〰</div>
    <div style="position:absolute;top:30%;left:30%;color:#ff496a;font-size:18px;filter:drop-shadow(0 0 9px #ff1744);">●</div>
    <div style="position:absolute;top:50%;left:65%;color:#ff496a;font-size:18px;filter:drop-shadow(0 0 9px #ff1744);">●</div>
    <div style="position:absolute;top:70%;left:47%;color:#ff496a;font-size:18px;filter:drop-shadow(0 0 9px #ff1744);">●</div>
    <div style="position:absolute;top:17%;left:75%;color:#ff496a;font-size:18px;filter:drop-shadow(0 0 9px #ff1744);">●</div>
    <div style="position:absolute;top:42%;left:48%;color:#ff496a;font-size:18px;filter:drop-shadow(0 0 9px #ff1744);">●</div>
    <div style="position:absolute;top:12%;left:10%;font-size:9px;color:#5e9bc3;">NORTH AMERICA</div>
    <div style="position:absolute;top:18%;left:53%;font-size:9px;color:#5e9bc3;">EUROPE</div>
    <div style="position:absolute;top:40%;left:73%;font-size:9px;color:#5e9bc3;">ASIA</div>
    <div style="position:absolute;top:73%;left:27%;font-size:9px;color:#5e9bc3;">SOUTH AMERICA</div>
    <div style="position:absolute;top:84%;left:60%;font-size:9px;color:#5e9bc3;">AFRICA</div>
    <div style="position:absolute;top:3%;left:0;right:0;height:2px;background:#00cfff;
    box-shadow:0 0 12px #00cfff;animation:scanline 3s linear infinite alternate;"></div>
    </div>
    """, unsafe_allow_html=True)

    # Central glowing shield core
    st.markdown("""
    <div style="height:180px;display:flex;align-items:center;justify-content:center;
    margin-top:-3px;position:relative;">
    <div style="width:135px;height:135px;border-radius:50%;
    border:2px solid #0e91c9;background:radial-gradient(circle,#0c3152,#071525 70%);
    display:flex;align-items:center;justify-content:center;animation:pulse 2.5s infinite;
    box-shadow:0 0 30px #00cfff33;">
    <div style="font-size:65px;filter:drop-shadow(0 0 12px #00cfff);">🛡️</div>
    </div>
    </div>
    <div style="text-align:center;margin-top:-35px;">
    <span style="display:inline-block;padding:7px 22px;border-radius:7px;
    background:#092c27;border:1px solid #147452;color:#35e7a6;font-weight:bold;
    font-size:12px;">SYSTEM PROTECTED</span><br>
    <span style="font-size:9px;color:#62b6a4;">DEMO STATUS · MONITORING SIMULATED</span>
    </div></div>
    """, unsafe_allow_html=True)

# RIGHT: ENGINE + ATTACK VECTORS
with right:
    st.markdown("""
    <div class="panel">
    <div class="panel-title">THREAT DETECTION ENGINE</div>
    <div class="panel-sub">AI-powered analysis · Demo visualization</div>
    <br>
    <div style="display:flex;gap:10px;align-items:center;">
    <div style="font-size:45px;">🧠</div>
    <div style="font-size:10px;line-height:1.8;color:#9ab4d0;">
    ◉ Behavior Analysis<br>◉ Anomaly Detection<br>
    ◉ ML Classification<br>◉ Threat Correlation
    </div></div><br>
    <div class="panel-sub">Processing status (illustrative)</div>
    <div style="height:7px;background:#142b42;border-radius:8px;">
    <div style="height:7px;width:87%;background:#00cfff;border-radius:8px;
    box-shadow:0 0 10px #00cfff;"></div></div>
    <div style;text-align:right;font-size:10px;color:#6ddfff;">87%</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
    <div class="panel-title">TOP ATTACK VECTORS</div>
    <div class="panel-sub">By percentage · Demo data</div><br>
    """, unsafe_allow_html=True)

    attack_data = [
        ("Malware", 36.7, "#ff365d"),
        ("Phishing", 24.1, "#ff4c58"),
        ("Exploits", 17.3, "#ff8b3d"),
        ("Unauthorized Access", 12.6, "#ffca50"),
        ("Other", 7.3, "#29d6a0"),
    ]

    for label, value, color in attack_data:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:6px;margin:9px 0;">
        <div style="width:105px;font-size:9px;color:#9ab3cd;">{label}</div>
        <div style="flex:1;background:#15283e;height:8px;border-radius:5px;">
        <div style="width:{value}%;height:8px;background:{color};border-radius:5px;
        box-shadow:0 0 6px {color}44;"></div></div>
        <div style="width:38px;text-align:right;font-size:9px;color:#d6e5f5;">{value}%</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------ BOTTOM ROW ------------------
st.write("")
b1, b2, b3, b4, b5 = st.columns([1,1,1,1,1], gap="small")

def mini_panel(title, icon, status, count, risk, color, caption):
    st.markdown(f"""
    <div class="panel" style="min-height:145px;">
    <div class="panel-title">{icon} &nbsp; {title}</div>
    <div class="panel-sub">Security status · Demo data</div>
    <br>
    <div style="color:{color};font-size:10px;font-weight:bold;">{status}</div>
    <div style="font-size:21px;color:#e6f4ff;font-weight:bold;">{count}</div>
    <div style="font-size:10px;color:#8ca8c7;">{caption}</div>
    <div style="font-size:10px;color:#ff627a;margin-top:5px;">At risk: {risk}</div>
    </div>
    """, unsafe_allow_html=True)

with b1:
    mini_panel("ENDPOINTS", "💻", "PROTECTED", "7,892", "23", "#28d6a0", "Devices monitored")

with b2:
    mini_panel("CLOUD SYSTEMS", "☁️", "PROTECTED", "1,256", "8", "#28d6a0", "Cloud assets")

with b3:
    mini_panel("NETWORK", "🌐", "PROTECTED", "4,325", "17", "#28d6a0", "Network nodes")

with b4:
    mini_panel("THREAT FEED", "📡", "MONITORING", "24,387", "428", "#44d8ff", "Events simulated")

with b5:
    st.markdown("""
    <div class="panel" style="min-height:145px;">
    <div class="panel-title">COMPLIANCE</div>
    <div class="panel-sub">Illustrative overview</div><br>
    <div style="display:flex;justify-content:space-around;text-align:center;">
    <div><span style="color:#36dca4;font-size:17px;">◉</span><br>
    <span style="font-size:8px;">ISO</span></div>
    <div><span style="color:#36dca4;font-size:17px;">◉</span><br>
    <span style="font-size:8px;">SOC2</span></div>
    <div><span style="color:#36dca4;font-size:17px;">◉</span><br>
    <span style="font-size:8px;">GDPR</span></div>
    <div><span style="color:#36dca4;font-size:17px;">◉</span><br>
    <span style="font-size:8px;">HIPAA</span></div>
    </div>
    </div>
    """, unsafe_allow_html=True)

# ------------------ ACTIVITY FEED + SCANNER ------------------
st.write("")
feed_col, scan_col = st.columns([1.15, 2.85])

with feed_col:
    st.markdown("""
    <div class="panel">
    <div class="panel-title">THREAT ACTIVITY FEED</div>
    <div class="panel-sub">Simulated event stream</div><br>
    """, unsafe_allow_html=True)

    feed_items = [
        ("CRITICAL", "Ransomware Pattern Detected", "Endpoint: DEMO-LAPTOP-01", "#ff365d"),
        ("HIGH", "Suspicious Login Attempt", "User: demo@example.local", "#ff8b3d"),
        ("HIGH", "Malicious URL Flagged", "Source: simulated URL", "#ff8b3d"),
        ("MEDIUM", "Unusual File Behavior", "File: sample.exe", "#ffca50"),
        ("LOW", "Phishing Test Identified", "Source: demo inbox", "#29d6a0"),
    ]
    for sev, title, detail, color in feed_items:
        st.markdown(f"""
        <div style="border-bottom:1px solid #132b42;padding:7px 0;">
        <span style="background:{color};color:#07111c;border-radius:4px;
        padding:3px 6px;font-size:8px;font-weight:bold;">{sev}</span>
        <span style="font-size:10px;color:#dceafa;"> {title}</span><br>
        <span style="font-size:9px;color:#6e89a8;">{detail}</span>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with scan_col:
    st.markdown("""
    <div class="panel">
    <div class="panel-title">SENTINEL MESSAGE SCANNER</div>
    <div class="panel-sub">Test message analysis · Detection engine integration pending</div>
    """, unsafe_allow_html=True)

    scan_input = st.text_area(
        "Paste SMS, email, message or URL to analyze",
        placeholder="Example: Your bank account is blocked. Click this link immediately to verify your details...",
        height=100,
        key="scanner_input"
    )

    if st.button("🔍 ANALYZE MESSAGE", use_container_width=True, key="scan_btn"):

        if scan_input.strip():

            # Analyze message
            result = analyze_message(scan_input)

            # Save scan to history
            save_scan({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "message": scan_input[:80],
                "score": result["score"],
                "verdict": result["verdict"],
                "level": result["level"]
            })

            score = result["score"]
            verdict = result["verdict"]
            level = result["level"]

            # ===============================
            # SECURITY ANALYSIS REPORT
            # ===============================

            st.markdown("---")
            st.markdown("## 🛡️ SECURITY ANALYSIS REPORT")

            # Risk status
            if level == "HIGH":
                status_color = "#ff4b4b"
                status_icon = "🚨"
                status_text = "HIGH RISK"

            elif level == "MEDIUM":
                status_color = "#ffb020"
                status_icon = "⚠️"
                status_text = "SUSPICIOUS"

            else:
                status_color = "#00d4aa"
                status_icon = "🛡️"
                status_text = "LOW RISK"

            # Status card
            st.markdown("### 🛡️ SCAN STATUS")

            if level == "HIGH":
                st.error(f"🚨 {status_text} — {verdict}")
            elif level == "MEDIUM":
                st.warning(f"⚠️ {status_text} — {verdict}")
            else:
                st.success(f"🛡️ {status_text} — {verdict}")
            # Risk score
            c1, c2 = st.columns([1, 2])

            with c1:
                st.metric("🎯 THREAT SCORE", f"{score}/100")

            with c2:
                st.markdown("### Risk Level Meter")
                st.progress(score / 100)

            st.markdown("""
            <div style="display:flex;justify-content:space-between;
            font-size:12px;color:#94a3b8;">
                <span>SAFE</span>
                <span>MODERATE</span>
                <span>DANGEROUS</span>
            </div>
            """, unsafe_allow_html=True)

           # Threat indicators
            st.markdown("---")
            st.markdown("### 🔍 DETECTED THREAT INDICATORS")

            if result["indicators"]:
                for indicator in result["indicators"]:
                    if isinstance(indicator, dict):
                        phrase = indicator.get("phrase", "Suspicious activity detected")
                        category = indicator.get("category", "Threat")
                    else:
                        phrase = str(indicator)
                        category = "Threat"

                    st.markdown(f"""
                    <div style="
                        background:#151f30;
                        border:1px solid #27364b;
                        padding:12px 15px;
                        border-radius:9px;
                        margin:6px 0;
                        color:#e2e8f0;">
                        ⚠️ &nbsp; {phrase}
                        <span style="color:#55d9ff;font-size:11px;">
                            &nbsp; [{category}]
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("No suspicious indicators detected.")

            # AI / ML INTELLIGENCE
            st.markdown("---")
            st.markdown("### 🧠 AI INTELLIGENCE")

            ai_col1, ai_col2 = st.columns(2)

            with ai_col1:
                st.metric(
                    "ML PREDICTION",
                    result.get("ml_prediction", "Unavailable")
                )

            with ai_col2:
                confidence = result.get("ml_confidence")
                st.metric(
                    "MODEL CONFIDENCE",
                    f"{confidence:.1f}%" if confidence is not None else "N/A"
                )

            st.markdown("### 🔍 AI EXPLANATION")
            st.info(result.get("explanation", "No explanation available."))
            if result.get("ml_error"):
             st.warning(f"ML Model Error: {result['ml_error']}")
            # Security recommendation
             st.markdown("---")
             st.markdown("### 💡 SECURITY RECOMMENDATION")

            st.markdown(f"""
            <div style="
                background:#102b28;
                border:1px solid #00d4aa55;
                border-radius:12px;
                padding:18px;
                color:#d1fae5;">
                🛡️ &nbsp; {result["advice"]}
            </div>
            """, unsafe_allow_html=True)

        else:
            st.warning("Paste a message or URL first.")

    st.markdown("</div>", unsafe_allow_html=True)

        

        # Threat Indicators
        	
# ------------------ FOOTER ------------------
st.markdown("""
<div style="text-align:center;color:#49647f;font-size:10px;padding:15px;">
SENTINEL AI · HACKATHON PROTOTYPE · DETECT BEFORE YOU TRUST ·
ALL DASHBOARD METRICS ARE SIMULATED
</div>
""", unsafe_allow_html=True)
# ================= SCAN HISTORY =================

st.markdown("---")
st.markdown("## 📊 SCAN HISTORY")

history = get_scans()

total_scans = len(history)
high_scans = sum(1 for x in history if x["level"] == "HIGH")
medium_scans = sum(1 for x in history if x["level"] == "MEDIUM")
low_scans = sum(1 for x in history if x["level"] == "LOW")

h1, h2, h3, h4 = st.columns(4)

h1.metric("Total Scans", total_scans)
h2.metric("High Risk", high_scans)
h3.metric("Medium Risk", medium_scans)
h4.metric("Low Risk", low_scans)
# Risk Distribution Chart
if total_scans > 0:
    st.markdown("### 📈 Threat Distribution")

    fig_history = go.Figure(data=[go.Pie(
        labels=["High Risk", "Medium Risk", "Low Risk"],
        values=[high_scans, medium_scans, low_scans],
        hole=0.65,
        marker=dict(colors=["#ff4b4b", "#ffb020", "#00d4aa"]),
        textinfo="label+value",
        textfont=dict(color="white")
    )])

    fig_history.update_layout(
        template="plotly_dark",
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(orientation="h", y=-0.1),
        margin=dict(t=20, b=20, l=10, r=10)
    )

    st.plotly_chart(fig_history, use_container_width=True)

if history:
    st.markdown("### 🕒 Recent Scans")

    for scan in reversed(history[-10:]):
        with st.container(border=True):
            st.write("🕒", scan["time"])
            st.write("**Message:**", scan["message"])

            if scan["level"] == "HIGH":
                st.error(f'{scan["verdict"]} | Risk Score: {scan["score"]}/100')
            elif scan["level"] == "MEDIUM":
                st.warning(f'{scan["verdict"]} | Risk Score: {scan["score"]}/100')
            else:
                st.success(f'{scan["verdict"]} | Risk Score: {scan["score"]}/100')
else:
    st.info("No scans yet. Analyze a message to populate your history.")

# ================= EXPORT SCAN REPORT =================

import pandas as pd

if history:
    st.markdown("---")
    st.markdown("## 📥 EXPORT SCAN REPORT")

    export_df = pd.DataFrame(history)

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ DOWNLOAD SCAN REPORT (CSV)",
        data=csv_data,
        file_name="sentinel_scan_report.csv",
        mime="text/csv",
        use_container_width=True
    )
    # ================= URL THREAT SCANNER =================

st.markdown("---")
st.markdown("## 🌐 URL THREAT SCANNER")

url_input = st.text_input(
    "Enter a URL to analyze",
    placeholder="https://example.com",
    key="sentinel_url_input"
)

if st.button("🔎 ANALYZE URL", key="sentinel_url_btn", use_container_width=True):

    if url_input.strip():
        url_result = analyze_url(url_input)

        url_score = url_result["risk_score"]
        url_verdict = url_result["classification"]

        st.markdown("### URL ANALYSIS REPORT")

        st.metric("URL THREAT SCORE", f"{url_score}/100")
        st.progress(min(max(url_score, 0), 100) / 100)

        if url_verdict == "Potentially Fraudulent":
            st.error(f"🚨 HIGH RISK — {url_verdict}")
        elif url_verdict == "Suspicious":
            st.warning(f"⚠️ SUSPICIOUS — {url_verdict}")
        elif url_verdict == "Invalid":
            st.error("❌ Invalid URL")
        else:
            st.success(f"🛡️ {url_verdict}")

        st.markdown("### 🔍 URL THREAT INDICATORS")

        if url_result["indicators"]:
            for item in url_result["indicators"]:
                st.warning(f"⚠️ {item}")
        else:
            st.success("No suspicious URL indicators detected.")

        st.markdown("### 💡 SECURITY RECOMMENDATIONS")

        for recommendation in url_result["recommendations"]:
            st.write(f"• {recommendation}")

    else:
        st.warning("Please enter a URL first.")

        # ==========================================================
# SENTINEL AI — INTELLIGENCE CENTER (NEW FEATURE INTEGRATION)
# ==========================================================

st.markdown("---")
st.markdown("""
<div class="panel">
    <div class="panel-title">🧠 SENTINEL AI INTELLIGENCE CENTER</div>
    <div class="panel-sub">MULTILINGUAL ANALYSIS • SCREENSHOT OCR • EMERGENCY RESPONSE</div>
</div>
""", unsafe_allow_html=True)

multi_tab, ocr_tab, emergency_tab = st.tabs([
    "🌍 Multilingual Scanner",
    "📸 Screenshot Scanner",
    "🚨 Emergency Response"
])

# ==========================================================
# 1. MULTILINGUAL SCANNER
# ==========================================================

with multi_tab:
    st.markdown("### 🌍 Multilingual Scam Detection")
    st.caption("Analyze suspicious messages written in supported Hinglish and Kanglish phrases.")

    multilingual_input = st.text_area(
        "Enter suspicious message",
        placeholder="Example: nimma bank account block agutte, otp share madi...",
        height=130,
        key="sentinel_multilingual_input"
    )

    if st.button("🌍 ANALYZE MULTILINGUAL MESSAGE", key="multi_scan_btn"):
        if multilingual_input.strip():
            try:
                multi_result = analyze_multilingual_message(multilingual_input)

                st.markdown("### 🔄 Language Normalization")

                st.write("**Original Message:**")
                st.info(multi_result.get("original_message", multilingual_input))

                st.write("**Normalized Message:**")
                st.info(multi_result.get("normalized_message", multilingual_input))

                detected_language = multi_result.get("detected_language", "Unknown")
                st.metric("Detected Language", detected_language)

                matched_phrases = multi_result.get("matched_phrases", [])

                if matched_phrases:
                    st.markdown("### 🧩 Recognized Phrases")
                    for phrase in matched_phrases:
                        st.write(
                            f'• {phrase.get("original", "")} → '
                            f'{phrase.get("normalized", "")}'
                        )

                detection = multi_result.get("detection_result", {})

                st.markdown("### 🛡️ THREAT ANALYSIS")

                if isinstance(detection, dict):
                    score = detection.get("score", detection.get("risk_score", 0))
                    level = detection.get("level", detection.get("risk_level", "UNKNOWN"))
                    verdict = detection.get("verdict", detection.get("classification", "Unknown"))

                    c1, c2, c3 = st.columns(3)
                    c1.metric("Risk Score", f"{score}/100")
                    c2.metric("Risk Level", str(level))
                    c3.metric("Verdict", str(verdict))

                    if str(level).upper() == "HIGH":
                        st.error(f"🚨 HIGH RISK — {verdict}")
                    elif str(level).upper() == "MEDIUM":
                        st.warning(f"⚠️ SUSPICIOUS — {verdict}")
                    else:
                        st.success(f"🛡️ {verdict}")

                    st.markdown("### 🔍 Threat Indicators")
                    indicators = detection.get("indicators", [])
                    if indicators:
                        for indicator in indicators:
                            if isinstance(indicator, dict):
                                st.warning(
                                    indicator.get("description")
                                    or indicator.get("name")
                                    or str(indicator)
                                )
                            else:
                                st.warning(str(indicator))
                    else:
                        st.info("No specific indicators returned.")

                    st.markdown("### 🧠 AI Explanation")
                    explanation = detection.get("explanation", "No explanation available.")
                    st.write(explanation)

                    st.markdown("### 💡 Safety Recommendations")
                    recommendations = detection.get(
                        "recommendations",
                        detection.get("advice", [])
                    )
                    if isinstance(recommendations, str):
                        recommendations = [recommendations]

                    for recommendation in recommendations or []:
                        st.write(f"• {recommendation}")

                else:
                    st.json(detection)

            except Exception as e:
                st.error(f"Multilingual analysis failed: {e}")
        else:
            st.warning("Please enter a message first.")

# ==========================================================
# 2. SCREENSHOT OCR SCANNER
# ==========================================================

with ocr_tab:
    st.markdown("### 📸 Screenshot Scam Detection")
    st.caption("Upload screenshots of suspicious SMS, WhatsApp, email or payment messages.")

    uploaded_screenshot = st.file_uploader(
        "Upload screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        key="sentinel_screenshot_upload"
    )

    if uploaded_screenshot:
        st.image(uploaded_screenshot, caption="Uploaded Screenshot", use_container_width=True)

        if st.button("📸 SCAN SCREENSHOT", key="ocr_scan_btn"):
            temp_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=Path(uploaded_screenshot.name).suffix
                ) as temp_file:
                    temp_file.write(uploaded_screenshot.getvalue())
                    temp_path = temp_file.name

                with st.spinner("Extracting text and analyzing threats..."):
                    screenshot_result = analyze_screenshot(temp_path)

                st.success("Screenshot processed successfully!")

                st.markdown("### 📊 OCR Quality")

                q1, q2 = st.columns(2)
                q1.metric(
                    "OCR Confidence",
                    f'{screenshot_result.get("ocr_confidence", 0)}%'
                )
                q2.metric(
                    "OCR Quality",
                    screenshot_result.get("ocr_quality", "Unknown")
                )

                if screenshot_result.get("ocr_warning"):
                    st.warning(screenshot_result["ocr_warning"])

                st.markdown("### 📝 Extracted Text")
                st.text_area(
                    "Recognized screenshot content",
                    screenshot_result.get("cleaned_text", ""),
                    height=150,
                    key="sentinel_ocr_output"
                )

                ocr_analysis = screenshot_result.get("message_analysis", {})
                ocr_detection = (
                    ocr_analysis.get("detection_result", {})
                    if isinstance(ocr_analysis, dict)
                    else {}
                )

                st.markdown("### 🛡️ THREAT ANALYSIS")

                if isinstance(ocr_detection, dict) and ocr_detection:
                    ocr_score = ocr_detection.get(
                        "score", ocr_detection.get("risk_score", 0)
                    )
                    ocr_level = ocr_detection.get(
                        "level", ocr_detection.get("risk_level", "UNKNOWN")
                    )
                    ocr_verdict = ocr_detection.get(
                        "verdict", ocr_detection.get("classification", "Unknown")
                    )

                    a, b, c = st.columns(3)
                    a.metric("Risk Score", f"{ocr_score}/100")
                    b.metric("Risk Level", str(ocr_level))
                    c.metric("Verdict", str(ocr_verdict))

                    if str(ocr_level).upper() == "HIGH":
                        st.error(f"🚨 HIGH RISK — {ocr_verdict}")
                    elif str(ocr_level).upper() == "MEDIUM":
                        st.warning(f"⚠️ SUSPICIOUS — {ocr_verdict}")
                    else:
                        st.success(f"🛡️ {ocr_verdict}")

                    st.markdown("### 🔍 Indicators")
                    for indicator in ocr_detection.get("indicators", []):
                        st.warning(str(indicator))

                    st.markdown("### 🧠 AI Explanation")
                    st.write(ocr_detection.get("explanation", "No explanation available."))

                    st.markdown("### 💡 Recommendations")
                    ocr_recommendations = ocr_detection.get(
                        "recommendations", ocr_detection.get("advice", [])
                    )
                    if isinstance(ocr_recommendations, str):
                        ocr_recommendations = [ocr_recommendations]

                    for recommendation in ocr_recommendations or []:
                        st.write(f"• {recommendation}")
                else:
                    st.json(ocr_analysis)

            except Exception as e:
                st.error(f"Screenshot analysis failed: {e}")

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

# ==========================================================
# 3. EMERGENCY RESPONSE ASSISTANT
# ==========================================================

with emergency_tab:
    st.markdown("### 🚨 Emergency Response Assistant")
    st.caption("Select what happened. SENTINEL AI will provide recommended safety steps.")

    incident_options = {
        "I shared an OTP": "otp_shared",
        "I clicked a suspicious link": "clicked_link",
        "I transferred money": "money_transferred",
        "I shared personal information": "personal_info_shared",
        "I received a suspicious message but did nothing": "not_interacted"
    }

    selected_incident = st.selectbox(
        "What happened?",
        list(incident_options.keys()),
        key="sentinel_emergency_select"
    )

    if st.button("🚨 GET EMERGENCY GUIDANCE", key="emergency_btn"):
        try:
            emergency_result = get_emergency_response(
                incident_options[selected_incident]
            )

            if emergency_result["urgency"] == "Critical":
                st.error(f'🚨 {emergency_result["urgency"].upper()}')
            elif emergency_result["urgency"] == "High":
                st.warning(f'⚠️ {emergency_result["urgency"].upper()}')
            else:
                st.success(f'🛡️ {emergency_result["urgency"].upper()}')

            st.markdown(f'## {emergency_result["title"]}')

            st.markdown("### ✅ Recommended Steps")
            for i, step in enumerate(emergency_result["steps"], 1):
                st.markdown(f"**{i}.** {step}")

            st.markdown("### 📞 Official Help Resources")
            resources = emergency_result.get("official_resources", {})

            for resource in resources.values():
                st.markdown(f'**{resource["name"]}**')
                if resource.get("number"):
                    st.markdown(f'**Number:** {resource["number"]}')
                if resource.get("website"):
                    st.markdown(f'**Website:** {resource["website"]}')
                st.caption(resource.get("purpose", ""))

            st.markdown("### 📢 Reporting Guidance")
            for guidance in emergency_result.get("reporting_guidance", []):
                st.write(f"• {guidance}")

            st.caption(emergency_result.get("disclaimer", ""))

        except Exception as e:
            st.error(f"Emergency response error: {e}")

# ==========================================================
# END INTELLIGENCE CENTER
# ==========================================================
