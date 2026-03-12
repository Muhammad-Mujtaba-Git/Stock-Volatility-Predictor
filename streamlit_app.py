import streamlit as st
import requests
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="GARCH Volatility Terminal", page_icon="📈", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');
html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; background-color: #0a0a0f; color: #e2e8f0; }
.stApp { background-color: #0a0a0f; }
[data-testid="stSidebar"] { background-color: #0f0f1a; border-right: 1px solid #1e2035; }
[data-testid="stSidebar"] * { color: #a0aec0 !important; }
.terminal-header { font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #4a5568; letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 4px; }
.ticker-display  { font-family: 'IBM Plex Mono', monospace; font-size: 48px; font-weight: 600; color: #f0f4ff; letter-spacing: -0.02em; line-height: 1; }
.accent-line     { height: 2px; background: linear-gradient(90deg, #3b82f6, #06b6d4, transparent); margin: 16px 0; border-radius: 2px; }
.metric-card  { background: #0f0f1a; border: 1px solid #1e2035; border-radius: 8px; padding: 16px 20px; margin-bottom: 12px; }
.metric-label { font-family: 'IBM Plex Mono', monospace; font-size: 10px; color: #4a5568; letter-spacing: 0.15em; text-transform: uppercase; margin-bottom: 6px; }
.metric-value { font-family: 'IBM Plex Mono', monospace; font-size: 28px; font-weight: 500; color: #63b3ed; letter-spacing: -0.02em; }
.metric-unit  { font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: #4a5568; margin-left: 4px; }
.section-title { font-family: 'IBM Plex Mono', monospace; font-size: 10px; color: #4a5568; letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 12px; margin-top: 24px; }
.forecast-table    { font-family: 'IBM Plex Mono', monospace; font-size: 13px; width: 100%; border-collapse: collapse; }
.forecast-table th { font-size: 10px; letter-spacing: 0.15em; text-transform: uppercase; color: #4a5568; padding: 8px 12px; border-bottom: 1px solid #1e2035; text-align: left; }
.forecast-table td { padding: 10px 12px; border-bottom: 1px solid #111827; color: #a0aec0; }
.forecast-table tr:hover td { background: #111827; color: #e2e8f0; }
.vol-value { color: #63b3ed; font-weight: 500; }
.risk-badge  { display: inline-block; padding: 4px 12px; border-radius: 4px; font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 500; letter-spacing: 0.1em; text-transform: uppercase; }
.risk-low    { background: #064e3b; color: #6ee7b7; border: 1px solid #065f46; }
.risk-medium { background: #78350f; color: #fcd34d; border: 1px solid #92400e; }
.risk-high   { background: #7f1d1d; color: #fca5a5; border: 1px solid #991b1b; }
.stSelectbox label, .stSlider label { font-family: 'IBM Plex Mono', monospace !important; font-size: 10px !important; color: #4a5568 !important; letter-spacing: 0.15em !important; text-transform: uppercase !important; }
.stButton > button { width: 100%; background: linear-gradient(135deg, #1d4ed8, #0891b2); color: white; border: none; border-radius: 6px; padding: 12px; font-family: 'IBM Plex Mono', monospace; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 500; cursor: pointer; margin-top: 16px; }
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

API_URL    = "https://muhammadmujtabaaiml-stockvolatilitypredictor.hf.space/predict"
PRETRAINED = ["SYS.KA", "TRG.KA", "ENGRO.KA", "LUCK.KA"]
TICKER_NAMES = {"SYS.KA": "Systems Limited", "TRG.KA": "TRG Pakistan", "ENGRO.KA": "Engro Corporation", "LUCK.KA": "Lucky Cement"}

def get_risk(avg_vol):
    if avg_vol < 1.5:   return "LOW RISK",    "risk-low"
    elif avg_vol < 3.0: return "MEDIUM RISK", "risk-medium"
    else:               return "HIGH RISK",   "risk-high"

def build_chart(dates, values):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=dates, y=values, fill='tozeroy', fillcolor='rgba(59,130,246,0.06)',
                             line=dict(color='rgba(59,130,246,0)', width=0), showlegend=False, hoverinfo='skip'))
    fig.add_trace(go.Scatter(x=dates, y=values, mode='lines+markers',
                             line=dict(color='#3b82f6', width=2.5, shape='spline'),
                             marker=dict(size=7, color='#0a0a0f', line=dict(color='#3b82f6', width=2)),
                             hovertemplate='<b>%{x}</b><br>Volatility: %{y:.4f}%<extra></extra>'))
    fig.update_layout(
        paper_bgcolor='#0a0a0f', plot_bgcolor='#0a0a0f',
        margin=dict(l=0, r=0, t=16, b=0), height=340, showlegend=False,
        xaxis=dict(showgrid=False, tickfont=dict(family='IBM Plex Mono', size=10, color='#4a5568'), tickformat='%b %d', linecolor='#1e2035', zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='#111827', gridwidth=1, tickfont=dict(family='IBM Plex Mono', size=10, color='#4a5568'), ticksuffix='%', zeroline=False),
        hoverlabel=dict(bgcolor='#111827', bordercolor='#1e2035', font=dict(family='IBM Plex Mono', size=12, color='#e2e8f0')),
    )
    return fig

# Sidebar
with st.sidebar:
    st.markdown('<div class="terminal-header">GARCH Terminal v1.0</div>', unsafe_allow_html=True)
    st.markdown('<div class="accent-line"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Instrument</div>', unsafe_allow_html=True)
    selected = st.selectbox("Ticker Symbol", PRETRAINED + ["OTHER"], label_visibility="collapsed")
    if selected == "OTHER":
        ticker = st.text_input("Enter Ticker", placeholder="e.g. OGDC.KA", label_visibility="collapsed").strip().upper()
    else:
        ticker = selected
    st.markdown('<div class="section-title">Parameters</div>', unsafe_allow_html=True)
    period  = st.selectbox("Historical Period", ["5y", "10y", "max"], label_visibility="collapsed")
    horizon = st.slider("Forecast Horizon (days)", min_value=1, max_value=5, value=5)
    run     = st.button("RUN FORECAST")
    st.markdown('<div style="margin-top:40px;"><div class="metric-label">Pre-trained Models</div><div style="margin-top:8px;">', unsafe_allow_html=True)
    for t in PRETRAINED:
        st.markdown(f'<div style="font-family:IBM Plex Mono;font-size:11px;color:#2d3748;padding:3px 0;">● {t} — {TICKER_NAMES[t]}</div>', unsafe_allow_html=True)
    st.markdown("</div></div>", unsafe_allow_html=True)

# Main
if not run:
    st.markdown("""
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:60vh;text-align:center;">
        <div class="terminal-header" style="margin-bottom:12px;">Pakistan Stock Exchange</div>
        <div class="ticker-display">GARCH</div>
        <div style="font-family:IBM Plex Mono;font-size:14px;color:#2d3748;margin-top:8px;letter-spacing:0.1em;">VOLATILITY FORECASTING TERMINAL</div>
        <div class="accent-line" style="width:200px;margin:20px auto;"></div>
        <div style="font-family:IBM Plex Sans;font-size:13px;color:#2d3748;">Select a ticker and parameters in the sidebar, then run the forecast.</div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

if not ticker:
    st.error("Please enter a ticker symbol.")
    st.stop()

with st.spinner("Fetching data & computing forecast..."):
    try:
        response = requests.post(API_URL, json={"ticker": ticker, "period": period, "horizon": horizon}, timeout=60)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to the API. Make sure your FastAPI server is running on port 8000.")
        st.stop()
    except requests.exceptions.HTTPError as e:
        st.error(f"API Error: {response.json().get('detail', str(e))}")
        st.stop()
    except Exception as e:
        st.error(f"Unexpected error: {e}")
        st.stop()

prediction   = data["prediction"]
dates        = list(prediction.keys())
values       = list(prediction.values())
avg_vol      = sum(values) / len(values)
company_name = TICKER_NAMES.get(ticker, ticker)
risk_label, risk_class = get_risk(avg_vol)

# Header
col_title, col_badge = st.columns([3, 1])
with col_title:
    st.markdown(f'<div class="terminal-header">{company_name}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ticker-display">{ticker}</div>', unsafe_allow_html=True)
with col_badge:
    st.markdown(f'<div style="text-align:right;padding-top:16px;"><span class="risk-badge {risk_class}">{risk_label}</span></div>', unsafe_allow_html=True)
st.markdown('<div class="accent-line"></div>', unsafe_allow_html=True)

# Metrics
m1, m2, m3, m4 = st.columns(4)
for col, label, val in [
    (m1, "Avg Volatility",  avg_vol),
    (m2, "Peak Volatility", max(values)),
    (m3, "Min Volatility",  min(values)),
    (m4, "Horizon",         horizon),
]:
    unit = "days" if label == "Horizon" else "%"
    fmt  = f"{int(val)}" if label == "Horizon" else f"{val:.4f}"
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{fmt}<span class="metric-unit">{unit}</span></div>
    </div>""", unsafe_allow_html=True)

# Chart
st.markdown('<div class="section-title">Volatility Forecast</div>', unsafe_allow_html=True)
st.plotly_chart(build_chart(dates, values), use_container_width=True, config={"displayModeBar": False})

# Table
st.markdown('<div class="section-title">Daily Breakdown</div>', unsafe_allow_html=True)
rows = "".join(
    f"<tr><td>{i+1}</td><td>{datetime.fromisoformat(d).strftime('%a, %b %d')}</td><td class='vol-value'>{v:.4f}%</td></tr>"
    for i, (d, v) in enumerate(zip(dates, values))
)
st.markdown(f"""
<table class="forecast-table">
    <thead><tr><th>#</th><th>Date</th><th>Volatility</th></tr></thead>
    <tbody>{rows}</tbody>
</table>
""", unsafe_allow_html=True)
