"""TradingAgents A股分析 — Streamlit Web UI."""

from __future__ import annotations

import sys
import textwrap
import time
from datetime import date
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

load_dotenv(_PROJECT_ROOT / ".env", override=True)

from tradingagents.default_config import DEFAULT_CONFIG  # noqa: E402

from web.components.progress_panel import render_progress  # noqa: E402
from web.components.report_viewer import render_report  # noqa: E402
from web.components.sidebar import render_sidebar  # noqa: E402
from web.components.llm_config_view import render_llm_config_view  # noqa: E402
from web.history import extract_signal, load_analysis  # noqa: E402
from web.progress import ProgressTracker  # noqa: E402
from web.runner import run_analysis_in_thread  # noqa: E402

# ── Page config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="VibeInvesTradingAgents A股分析",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@300;500;700&family=JetBrains+Mono:wght@400;700&display=swap');

/* Hide Streamlit chrome */
#MainMenu, footer, div[data-testid="stDecoration"],
button[data-testid="stBaseButton-header"],
div[data-testid="stToolbar"] { display: none !important; }

:root {
--primary: #ff5a1f;
--primary-glow: rgba(255, 90, 31, 0.2);
--bg: #050505;
--glass-bg: rgba(15, 15, 15, 0.65);
--glass-border: rgba(255, 255, 255, 0.06);
--text-main: #f5f1eb;
--text-dim: #777;
--accent-green: #22c55e;
--accent-red: #ef4444;
}

html, body, [class*="css"] {
font-family: 'Inter', -apple-system, sans-serif;
background: var(--bg);
color: var(--text-main);
}

h1, h2, h3, h4, h5, h6 {
font-family: 'Space Grotesk', sans-serif !important;
letter-spacing: -0.02em !important;
font-weight: 700 !important;
}

code, pre, [data-testid="stMetricValue"] {
font-family: 'JetBrains Mono', monospace !important;
}

.stApp {
background: radial-gradient(circle at 50% -20%, #1a1a1a 0%, #050505 100%);
}

/* Glassmorphism Classes */
.glass-card {
background: var(--glass-bg) !important;
backdrop-filter: blur(16px) !important;
-webkit-backdrop-filter: blur(16px) !important;
border: 1px solid var(--glass-border) !important;
border-radius: 20px !important;
padding: 2.5rem !important;
box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.6) !important;
}

.glass-panel {
background: rgba(20, 20, 20, 0.4) !important;
backdrop-filter: blur(10px) !important;
border: 1px solid var(--glass-border) !important;
border-radius: 12px !important;
padding: 1.5rem !important;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
background: rgba(8, 8, 8, 0.9) !important;
backdrop-filter: blur(20px) !important;
border-right: 1px solid var(--glass-border) !important;
}

/* Metric Styling */
.stMetric label { 
color: var(--text-dim) !important; 
font-family: 'Space Grotesk', sans-serif !important;
text-transform: uppercase !important;
letter-spacing: 0.12em !important;
font-size: 0.65rem !important; 
font-weight: 500 !important;
}
.stMetric [data-testid="stMetricValue"] {
color: var(--primary) !important;
font-weight: 700 !important;
font-size: 2rem !important;
}

/* Progress Bar */
.stProgress > div > div > div {
background: linear-gradient(90deg, #ff5a1f, #ff8c42) !important;
height: 6px !important;
border-radius: 10px !important;
box-shadow: 0 0 10px var(--primary-glow) !important;
}

/* Primary Button */
button[kind="primary"] {
background: var(--primary) !important;
border: none !important;
font-family: 'Space Grotesk', sans-serif !important;
font-weight: 700 !important;
text-transform: uppercase !important;
letter-spacing: 0.1em !important;
padding: 0.6rem 2.5rem !important;
border-radius: 10px !important;
box-shadow: 0 4px 20px var(--primary-glow) !important;
transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
button[kind="primary"]:hover {
transform: translateY(-2px) !important;
box-shadow: 0 8px 30px var(--primary-glow) !important;
filter: brightness(1.15) !important;
}

/* Secondary Button (History) */
button[kind="secondary"] {
background: rgba(255, 255, 255, 0.02) !important;
border: 1px solid var(--glass-border) !important;
color: var(--text-dim) !important;
font-family: 'JetBrains Mono', monospace !important;
font-size: 0.75rem !important;
border-radius: 8px !important;
transition: all 0.3s ease !important;
}
button[kind="secondary"]:hover {
background: rgba(255, 90, 31, 0.08) !important;
border-color: var(--primary) !important;
color: var(--primary) !important;
}

/* Expander Styling */
.stExpander {
background: rgba(255, 255, 255, 0.01) !important;
border: 1px solid var(--glass-border) !important;
border-radius: 12px !important;
overflow: hidden !important;
}

/* Tab Styling */
.stTabs [data-baseweb="tab-list"] {
gap: 2.5rem !important;
border-bottom: 1px solid var(--glass-border) !important;
}
.stTabs [data-baseweb="tab"] {
font-family: 'Space Grotesk', sans-serif !important;
font-weight: 500 !important;
color: var(--text-dim) !important;
padding-bottom: 0.8rem !important;
}
.stTabs [aria-selected="true"] {
color: var(--primary) !important;
border-bottom-color: var(--primary) !important;
}

/* Input Fields */
input[data-testid="stTextInputRootElement"] input,
.stTextInput input, .stDateInput input {
background: rgba(0, 0, 0, 0.2) !important;
border: 1px solid var(--glass-border) !important;
border-radius: 10px !important;
color: var(--text-main) !important;
font-family: 'JetBrains Mono', monospace !important;
padding: 0.7rem !important;
}
.stTextInput input:focus, .stDateInput input:focus {
border-color: var(--primary) !important;
box-shadow: 0 0 0 1px var(--primary) !important;
}

/* Custom Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.2); }

/* Animations */
@keyframes slideUpFade {
from { opacity: 0; transform: translateY(30px); }
to { opacity: 1; transform: translateY(0); }
}
.animate-in {
animation: slideUpFade 1s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
</style>""",
    unsafe_allow_html=True,
)


# ── Build config ─────────────────────────────────────────────────────────────

def _build_config(llm_name: str = None) -> dict:
    import os
    config = DEFAULT_CONFIG.copy()
    
    selected_llm = None
    if llm_name:
        from cli.llm_config import load_providers
        providers = load_providers()
        selected_llm = next((p for p in providers if p["name"] == llm_name), None)
        
    if not selected_llm:
        selected_llm = st.session_state.get("selected_llm")

    if selected_llm:
        config["llm_provider"] = selected_llm["provider_type"]
        config["deep_think_llm"] = selected_llm.get("deep_think_llm") or os.getenv("DEEP_THINK_LLM", "gpt-4o")
        config["quick_think_llm"] = selected_llm.get("quick_think_llm") or os.getenv("QUICK_THINK_LLM", "gpt-4o-mini")
        config["backend_url"] = selected_llm.get("base_url")
        config["api_key"] = selected_llm.get("api_key")
    else:
        config["llm_provider"] = os.getenv("LLM_PROVIDER", "minimax")
        config["deep_think_llm"] = os.getenv("DEEP_THINK_LLM", "MiniMax-M2.7")
        config["quick_think_llm"] = os.getenv("QUICK_THINK_LLM", "MiniMax-M2.7-highspeed")
        config["backend_url"] = os.getenv("BACKEND_URL", None)

    config["data_vendors"] = {
        "core_stock_apis": "a_stock",
        "technical_indicators": "a_stock",
        "fundamental_data": "a_stock",
        "news_data": "a_stock",
        "signal_data": "a_stock",
    }
    config["max_debate_rounds"] = int(os.getenv("MAX_DEBATE_ROUNDS", 1))
    config["max_risk_discuss_rounds"] = int(os.getenv("MAX_RISK_DISCUSS_ROUNDS", 1))
    config["output_language"] = os.getenv("OUTPUT_LANGUAGE", "Chinese")
    return config


# ── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    render_sidebar()


# ── Handle "Start Analysis" trigger ──────────────────────────────────────────

start_req = st.session_state.pop("start_analysis", None)
if start_req:
    tracker = ProgressTracker(
        ticker=start_req["ticker"],
        trade_date=start_req["trade_date"],
        analysis_type=start_req.get("analysis_type", "stock"),
    )
    st.session_state["tracker"] = tracker
    run_analysis_in_thread(
        ticker=start_req["ticker"],
        trade_date=start_req["trade_date"],
        config=_build_config(start_req.get("llm_name")),
        tracker=tracker,
    )


# ── Main area state machine ─────────────────────────────────────────────────

tracker: ProgressTracker | None = st.session_state.get("tracker")
viewing_history: str | None = st.session_state.get("viewing_history")

# State 1: Viewing a historical analysis
if viewing_history:
    try:
        state = load_analysis(viewing_history)
        signal = extract_signal(state)
        ticker = Path(viewing_history).parent.parent.name
        trade_date = Path(viewing_history).stem.replace("full_states_log_", "")
        render_report(state, ticker, trade_date, signal)
    except Exception as exc:
        st.error(f"加载失败: {exc}")

# State 2: Analysis running
elif tracker and tracker.is_running:
    render_progress(tracker)
    time.sleep(2)
    st.rerun()

# State 6: LLM Configuration View
elif st.session_state.get("show_llm_config"):
    render_llm_config_view()

# State 3: Analysis complete
elif tracker and tracker.is_complete:
    render_report(
        tracker.final_state,
        tracker.ticker,
        tracker.trade_date,
        tracker.signal,
        elapsed=tracker.elapsed,
    )

# State 4: Analysis errored
elif tracker and tracker.error:
    st.error(f"分析失败: {tracker.error}")
    if st.button("重试"):
        st.session_state.pop("tracker", None)
        st.rerun()

# State 5: New Analysis Input View
elif st.session_state.get("show_input_view"):
    st.markdown(
        """<div class="animate-in" style="
display: flex;
flex-direction: column;
align-items: center;
justify-content: center;
margin-top: 10vh;
text-align: center;
">
<div style="font-family: 'Space Grotesk', sans-serif; font-size: 3.5rem; font-weight: 700; margin-bottom: 1rem;">
INITIATE <span style="color: var(--primary);">ANALYSIS</span>
</div>
<div style="color: #aaa; margin-bottom: 3rem; font-size: 1.1rem; font-family: 'JetBrains Mono', monospace;">
AWAITING TARGET TICKER AND DATE
</div>
</div>""",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        analysis_type_label = st.radio(
            "分析类型",
            ["个股分析", "基金投研"],
            index=0,
            horizontal=True,
            key="main_analysis_type_selector"
        )
        analysis_type = "stock" if analysis_type_label == "个股分析" else "fund"

        ticker_label = "股票代码" if analysis_type == "stock" else "基金代码"
        ticker_placeholder = "例: 300750" if analysis_type == "stock" else "例: 000001"
        ticker_help = "输入6位A股代码" if analysis_type == "stock" else "输入6位基金代码"

        ticker = st.text_input(ticker_label, placeholder=ticker_placeholder, help=ticker_help)
        trade_date = st.date_input("分析日期", value=date.today())

        from cli.llm_config import load_providers
        providers = load_providers()
        provider_names = [p["name"] for p in providers]
        
        selected_llm_name = st.selectbox(
            "选择分析模型",
            options=provider_names,
            key="main_selected_llm_name",
            help="在模型配置中管理更多服务商"
        )
        st.session_state["selected_llm"] = next((p for p in providers if p["name"] == selected_llm_name), providers[0] if providers else None)

        if st.button("⚙️ 管理大模型配置", use_container_width=True):
            st.session_state["show_llm_config"] = True
            st.session_state["show_input_view"] = False
            st.rerun()

        st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)

        c_btn1, c_btn2 = st.columns(2)
        with c_btn1:
            if st.button("返回", use_container_width=True):
                st.session_state["show_input_view"] = False
                st.rerun()
        with c_btn2:
            if st.button("⚡ 启动", type="primary", use_container_width=True):
                if ticker:
                    st.session_state["start_analysis"] = {
                        "ticker": ticker.strip(),
                        "trade_date": trade_date.strftime("%Y-%m-%d"),
                        "llm_name": selected_llm_name,
                        "analysis_type": analysis_type,
                    }
                    st.session_state["viewing_history"] = None
                    st.session_state["show_input_view"] = False
                    st.rerun()
                else:
                    st.error(f"请输入{ticker_label}")

# State 0: Idle — welcome screen
else:
    st.markdown(
        """<div class="animate-in" style="
display: flex;
flex-direction: column;
align-items: center;
justify-content: center;
min-height: 65vh;
text-align: center;
padding: 2rem;
">
<!-- Decorative Background Element -->
<div style="
position: absolute;
top: 10%;
left: 50%;
transform: translateX(-50%);
font-size: 20rem;
font-family: 'Space Grotesk', sans-serif;
font-weight: 700;
color: rgba(255, 90, 31, 0.03);
z-index: -1;
user-select: none;
pointer-events: none;
">
QUANT
</div>
<div style="
background: linear-gradient(135deg, #ff5a1f 0%, #ff8c42 100%);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
font-size: 1.2rem;
font-family: 'JetBrains Mono', monospace;
font-weight: 700;
letter-spacing: 0.4em;
margin-bottom: 1rem;
text-transform: uppercase;
">
Autonomous Intelligence
</div>
<div style="
font-family: 'Space Grotesk', sans-serif;
font-size: 4.5rem;
font-weight: 700;
letter-spacing: -0.05em;
line-height: 1;
margin-bottom: 2rem;
">
VibeInves<span style="color: var(--primary);">TradingAgents</span>
</div>
<div class="glass-card" style="max-width: 650px; position: relative;">
<div style="
position: absolute;
top: -1px;
left: 20px;
right: 20px;
height: 1px;
background: linear-gradient(90deg, transparent, var(--primary), transparent);
"></div>
<div style="color: #ccc; font-size: 1.15rem; line-height: 1.8; margin-bottom: 2rem;">
集成 <span style="color: var(--primary); font-weight: 600;">7位顶级AI分析师</span> 的集体智慧，<br>
通过激烈的多空对抗辩论与实时风控，<br>
为您穿透 A 股市场的迷雾，捕捉投资先机。
</div>
<div style="display: flex; justify-content: center; gap: 3rem; padding-top: 2rem; border-top: 1px solid var(--glass-border);">
<div style="text-align: center;">
<div style="font-family: 'JetBrains Mono', monospace; font-size: 1.5rem; font-weight: 700; color: var(--primary);">7+</div>
<div style="font-size: 0.7rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.3rem;">Expert Agents</div>
</div>
<div style="text-align: center;">
<div style="font-family: 'JetBrains Mono', monospace; font-size: 1.5rem; font-weight: 700; color: var(--primary);">24/7</div>
<div style="font-size: 0.7rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.3rem;">Real-time Analysis</div>
</div>
<div style="text-align: center;">
<div style="font-family: 'JetBrains Mono', monospace; font-size: 1.5rem; font-weight: 700; color: var(--primary);">A-Share</div>
<div style="font-size: 0.7rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.3rem;">Market Focus</div>
</div>
</div>
</div>
<div style="
margin-top: 4rem;
padding: 0.8rem 1.5rem;
border-radius: 30px;
background: rgba(255, 255, 255, 0.03);
border: 1px solid var(--glass-border);
color: #555;
font-family: 'JetBrains Mono', monospace;
font-size: 0.8rem;
display: flex;
align-items: center;
gap: 1.5rem;
">
<span style="display: flex; align-items: center; gap: 0.5rem;">
<span style="width: 8px; height: 8px; background: var(--accent-green); border-radius: 50%; box-shadow: 0 0 8px var(--accent-green);"></span>
SYSTEM OPERATIONAL
</span>
<span style="width: 1px; height: 12px; background: #333;"></span>
<span>V2.0.0-REFINE</span>
</div>
</div>""",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🚀 开始分析吧", type="primary", use_container_width=True):
            st.session_state["show_input_view"] = True
            st.rerun()
        
        st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
        
        if st.button("⚙️ 模型配置", use_container_width=True):
            st.session_state["show_llm_config"] = True
            st.rerun()

