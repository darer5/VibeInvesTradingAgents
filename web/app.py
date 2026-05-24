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
from web.history import extract_signal, load_analysis, get_history  # noqa: E402
from web.progress import ProgressTracker  # noqa: E402
from web.runner import run_analysis_in_thread  # noqa: E402

# ── Page config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="VibeInvesTradingAgents A股分析",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Handle Query Parameters reactively ───────────────────────────────────────
qp = st.query_params

if "reset" in qp:
    st.session_state["viewing_history"] = None
    st.session_state.pop("tracker", None)
    st.session_state["start_analysis"] = None
    st.session_state["show_llm_config"] = False
    st.session_state["selected_stage_id"] = None
    st.query_params.clear()
    st.rerun()

if "view_history" in qp:
    st.session_state["viewing_history"] = qp["view_history"]
    st.session_state["start_analysis"] = None
    st.session_state["show_llm_config"] = False
else:
    st.session_state["viewing_history"] = None

if "selected_stage" in qp:
    st.session_state["selected_stage_id"] = qp["selected_stage"]

# ── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@400;500;600;700&family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap');

/* Hide Streamlit chrome */
#MainMenu, footer, div[data-testid="stDecoration"],
div[data-testid="stToolbar"] { display: none !important; }

/* Cosmic Obsidian Base Theme */
:root {
  --primary-orange: #FF6B00;
  --primary-orange-glow: rgba(255, 107, 0, 0.28);
  --neon-green: #00FF94;
  --neon-green-glow: rgba(0, 255, 148, 0.25);
  --obsidian-bg: #050507;
  --obsidian-panel: rgba(18, 20, 29, 0.72);
  --obsidian-border: rgba(255, 255, 255, 0.08);
  --text-main: #f3f4f6;
  --text-dim: #8e929e;
}

html, body, [class*="css"] {
  font-family: 'Outfit', 'Inter', -apple-system, sans-serif;
  background: var(--obsidian-bg);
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
  background: radial-gradient(circle at 10% 10%, rgba(255, 107, 0, 0.04) 0%, rgba(0, 255, 148, 0.02) 40%, #050507 75%) !important;
}

/* Premium Aero Glassmorphism */
.glass-card {
  background: var(--obsidian-panel) !important;
  backdrop-filter: blur(24px) !important;
  -webkit-backdrop-filter: blur(24px) !important;
  border: 1px solid var(--obsidian-border) !important;
  border-radius: 20px !important;
  padding: 2rem !important;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.9), inset 0 1px 1px rgba(255, 255, 255, 0.05) !important;
  position: relative;
  overflow: hidden;
}

.glass-panel {
  background: rgba(16, 17, 24, 0.6) !important;
  backdrop-filter: blur(18px) !important;
  -webkit-backdrop-filter: blur(18px) !important;
  border: 1px solid var(--obsidian-border) !important;
  border-radius: 16px !important;
  padding: 1.5rem !important;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7) !important;
}

/* High-fidelity Inputs styling */
input[data-testid="stTextInputRootElement"] input,
.stTextInput input, .stDateInput input {
  background: rgba(0, 0, 0, 0.5) !important;
  border: 1px solid rgba(255, 255, 255, 0.06) !important;
  border-radius: 12px !important;
  color: var(--text-main) !important;
  font-family: 'JetBrains Mono', monospace !important;
  padding: 0.75rem !important;
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.6) !important;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
input[data-testid="stTextInputRootElement"] input:focus,
.stTextInput input:focus, .stDateInput input:focus {
  border-color: rgba(255, 107, 0, 0.6) !important;
  box-shadow: 0 0 12px rgba(255, 107, 0, 0.25), inset 0 2px 4px rgba(0,0,0,0.6) !important;
}

/* Tabs and metrics customization */
.stTabs [data-baseweb="tab-list"] {
  gap: 2.2rem !important;
  border-bottom: 1px solid var(--obsidian-border) !important;
}
.stTabs [data-baseweb="tab"] {
  font-family: 'Space Grotesk', sans-serif !important;
  font-weight: 600 !important;
  color: var(--text-dim) !important;
  padding-bottom: 0.8rem !important;
  font-size: 0.9rem !important;
  letter-spacing: 0.02em !important;
}
.stTabs [aria-selected="true"] {
  color: var(--primary-orange) !important;
  border-bottom-color: var(--primary-orange) !important;
  text-shadow: 0 0 8px rgba(255, 107, 0, 0.2);
}

/* Custom Fine Expander styling */
div[data-testid="stExpander"] {
  background: rgba(255, 255, 255, 0.015) !important;
  border: 1px solid rgba(255, 255, 255, 0.04) !important;
  border-radius: 16px !important;
  overflow: hidden !important;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
  margin-bottom: 0.8rem !important;
}
div[data-testid="stExpander"]:hover {
  background: rgba(255, 255, 255, 0.025) !important;
  border-color: rgba(255, 107, 0, 0.28) !important;
  box-shadow: 0 8px 30px rgba(255, 107, 0, 0.05), 0 4px 20px rgba(0, 0, 0, 0.4) !important;
  transform: translateY(-1px);
}
div[data-testid="stExpander"] details summary {
  padding: 1rem 1.2rem !important;
  font-family: 'Space Grotesk', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.95rem !important;
}

/* Premium Primary Button styling */
button[kind="primary"] {
  background: linear-gradient(135deg, #FF6B00 0%, #ff8c42 100%) !important;
  border: none !important;
  font-family: 'Space Grotesk', sans-serif !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.12em !important;
  padding: 0.7rem 2.5rem !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 25px rgba(255, 107, 0, 0.35) !important;
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
button[kind="primary"]:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 35px rgba(255, 107, 0, 0.5) !important;
  filter: brightness(1.1) !important;
}

/* 1. Custom History List Cards */
.custom-history-list {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  margin-top: 0.5rem;
}

.custom-history-card {
  display: flex;
  align-items: center;
  padding: 0.75rem 1rem;
  background: rgba(255, 255, 255, 0.015);
  border: 1px solid rgba(255, 255, 255, 0.04);
  border-radius: 12px;
  text-decoration: none !important;
  color: var(--text-dim) !important;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.8rem;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
}

.custom-history-card:hover {
  background: rgba(255, 107, 0, 0.06) !important;
  border-color: rgba(255, 107, 0, 0.3) !important;
  color: #fff !important;
  transform: translateX(6px);
  box-shadow: -4px 0 0 var(--primary-orange), 0 8px 24px rgba(255, 107, 0, 0.12) !important;
}

.custom-history-card .history-icon {
  margin-right: 0.7rem;
  font-size: 1rem;
}

.custom-history-card .history-ticker {
  font-weight: 700;
  color: #fff;
  margin-right: 0.5rem;
}

.custom-history-card .history-date {
  margin-left: auto;
  font-size: 0.75rem;
  opacity: 0.5;
}

/* 2. Custom Analyst Cards Grid Layout */
.custom-analyst-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 0.5rem;
  margin-top: 0.8rem;
  margin-bottom: 1.5rem;
}

@media (max-width: 1400px) {
  .custom-analyst-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

.custom-analyst-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 0.75rem 0.4rem;
  background: rgba(255, 255, 255, 0.015);
  border: 1px solid rgba(255, 255, 255, 0.035);
  border-radius: 12px;
  text-decoration: none !important;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  min-height: 60px;
  position: relative;
  overflow: hidden;
}

/* Base status colors */
.custom-analyst-card.status-pending {
  color: #555861 !important;
}
.custom-analyst-card.status-pending:hover {
  background: rgba(255, 255, 255, 0.02) !important;
  border-color: rgba(255, 255, 255, 0.12) !important;
  color: var(--text-main) !important;
}

.custom-analyst-card.status-active {
  background: rgba(255, 107, 0, 0.08) !important;
  border-color: rgba(255, 107, 0, 0.4) !important;
  color: var(--primary-orange) !important;
  animation: active-glow-pulse 1.8s infinite ease-in-out;
}
.custom-analyst-card.status-active:hover {
  background: rgba(255, 107, 0, 0.15) !important;
  border-color: var(--primary-orange) !important;
  color: #fff !important;
}

.custom-analyst-card.status-done {
  background: rgba(0, 255, 148, 0.03) !important;
  border-color: rgba(0, 255, 148, 0.28) !important;
  color: var(--neon-green) !important;
}
.custom-analyst-card.status-done:hover {
  background: rgba(0, 255, 148, 0.08) !important;
  border-color: var(--neon-green) !important;
  color: #fff !important;
  box-shadow: 0 0 15px var(--neon-green-glow) !important;
}

/* Selected state overrides */
.custom-analyst-card.selected {
  background: rgba(255, 255, 255, 0.04) !important;
  box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.15), 0 8px 24px rgba(0, 0, 0, 0.5) !important;
}
.custom-analyst-card.selected.status-active {
  background: rgba(255, 107, 0, 0.12) !important;
  box-shadow: 0 0 0 2px var(--primary-orange), 0 12px 30px var(--primary-orange-glow) !important;
}
.custom-analyst-card.selected.status-done {
  background: rgba(0, 255, 148, 0.06) !important;
  box-shadow: 0 0 0 2px var(--neon-green), 0 12px 30px var(--neon-green-glow) !important;
}

/* Internal dots for premium look */
.custom-analyst-card .status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-bottom: 0.4rem;
  background: #3a3d46;
}
.custom-analyst-card.status-active .status-dot {
  background: var(--primary-orange);
  box-shadow: 0 0 8px var(--primary-orange);
}
.custom-analyst-card.status-done .status-dot {
  background: var(--neon-green);
  box-shadow: 0 0 8px var(--neon-green);
}

.custom-analyst-card .card-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.74rem;
  font-weight: 600;
  letter-spacing: -0.01em;
  text-align: center;
}

/* 3. Custom Post-Stages Grid (Synthesis & Validation - usually 5 stages) */
.custom-post-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 0.5rem;
  margin-top: 0.8rem;
  margin-bottom: 1.5rem;
}

@media (max-width: 1400px) {
  .custom-post-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

/* Active breathing keyframes */
@keyframes active-glow-pulse {
  0%, 100% {
    border-color: rgba(255, 107, 0, 0.35);
    box-shadow: 0 0 10px rgba(255, 107, 0, 0.08);
  }
  50% {
    border-color: rgba(255, 107, 0, 0.85);
    box-shadow: 0 0 22px rgba(255, 107, 0, 0.24);
  }
}

/* 4. Stats Grid - Super Premium Glowing KPI Dashboard */
.custom-stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.2rem;
  margin-top: 1.8rem;
  margin-bottom: 1.5rem;
}

@media (max-width: 900px) {
  .custom-stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.custom-stat-card {
  background: rgba(16, 17, 24, 0.5) !important;
  backdrop-filter: blur(20px) !important;
  -webkit-backdrop-filter: blur(20px) !important;
  border: 1px solid rgba(255, 255, 255, 0.05) !important;
  border-radius: 16px !important;
  padding: 1.2rem 0.8rem;
  text-align: center;
  box-shadow: 0 8px 32px rgba(0,0,0,0.6) !important;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  position: relative;
}

.custom-stat-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 107, 0, 0.2) !important;
  box-shadow: 0 12px 40px rgba(255, 107, 0, 0.04), 0 8px 32px rgba(0,0,0,0.8) !important;
}

.custom-stat-card .stat-label {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.68rem;
  color: var(--text-dim);
  letter-spacing: 0.15em;
  text-transform: uppercase;
  font-weight: 600;
}

.custom-stat-card .stat-value {
  font-family: 'JetBrains Mono', monospace;
  font-size: 2.1rem;
  font-weight: 700;
  color: var(--primary-orange);
  margin-top: 0.4rem;
  text-shadow: 0 0 15px rgba(255, 107, 0, 0.38);
}

/* 5. Custom Archive Grid Layout (2 columns for historical archive on main page) */
.custom-archive-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.65rem;
}

@media (max-width: 800px) {
  .custom-archive-grid {
    grid-template-columns: 1fr;
  }
}

/* Custom Navigation Reset Button */
.custom-back-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.45rem 0.9rem;
  background: rgba(255, 255, 255, 0.02) !important;
  border: 1px solid rgba(255, 255, 255, 0.05) !important;
  border-radius: 10px !important;
  text-decoration: none !important;
  color: var(--text-dim) !important;
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.76rem;
  font-weight: 600;
  letter-spacing: 0.01em;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}

.custom-back-btn:hover {
  background: rgba(255, 107, 0, 0.06) !important;
  border-color: rgba(255, 107, 0, 0.3) !important;
  color: #fff !important;
  transform: translateY(-1px);
  box-shadow: 0 8px 20px rgba(255, 107, 0, 0.15) !important;
}

/* Fine-tune scrollbars */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.06); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.15); }

/* Soft page transition */
@keyframes slideUpFade {
  from { opacity: 0; transform: translateY(18px); }
  to { opacity: 1; transform: translateY(0); }
}
.animate-in {
  animation: slideUpFade 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

/* ─────────────────────────────────────────────────────────────────────────────
 * 6. ZERO-DELAY DRILLDOWN PANELS & SUB-TABS
 * ────────────────────────────────────────────────────────────────────────── */
.custom-drilldown-card {
  display: none;
  opacity: 0;
}

.custom-drilldown-card.active {
  display: block !important;
  opacity: 1;
  animation: fadeInDrilldown 0.45s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes fadeInDrilldown {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Custom HTML Sub Tabs (for debate and risk) */
.custom-tab-container {
  margin-top: 0.5rem;
}

.custom-tab-header {
  display: flex;
  gap: 1rem;
  border-bottom: 1px solid var(--obsidian-border);
  margin-bottom: 1.5rem;
  padding-bottom: 0.2rem;
}

.custom-tab-btn {
  background: transparent !important;
  border: none !important;
  font-family: 'Space Grotesk', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.88rem !important;
  color: var(--text-dim) !important;
  padding: 0.5rem 0.2rem 0.8rem 0.2rem !important;
  cursor: pointer !important;
  position: relative;
  transition: all 0.28s ease !important;
  outline: none !important;
  box-shadow: none !important;
}

.custom-tab-btn:hover {
  color: var(--primary-orange) !important;
}

.custom-tab-btn.active {
  color: #fff !important;
}

.custom-tab-btn.active::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, var(--primary-orange), #ff8c42);
  box-shadow: 0 0 8px var(--primary-orange-glow);
}

.custom-tab-content {
  display: none;
  opacity: 0;
}

.custom-tab-content.active {
  display: block !important;
  opacity: 1;
  animation: fadeInDrilldown 0.4s ease forwards;
}
</style>
<script>
function switchDrilldownStage(stageId) {
  // 1. Switch active selected card styling
  const cards = document.querySelectorAll('.custom-analyst-card');
  cards.forEach(card => card.classList.remove('selected'));
  
  const targetCard = document.getElementById('node-card-' + stageId);
  if (targetCard) {
    targetCard.classList.add('selected');
  }
  
  // 2. Switch active report card panel visibility
  const panels = document.querySelectorAll('.custom-drilldown-card');
  panels.forEach(panel => panel.classList.remove('active'));
  
  const targetPanel = document.getElementById('report-card-' + stageId);
  if (targetPanel) {
    targetPanel.classList.add('active');
  }
}

function switchSubTab(event, stageId, tabId) {
  const card = document.getElementById('report-card-' + stageId);
  if (!card) return;
  
  // Disable active tab buttons
  const buttons = card.querySelectorAll('.custom-tab-btn');
  buttons.forEach(btn => btn.classList.remove('active'));
  
  // Enable current button
  event.currentTarget.classList.add('active');
  
  // Hide all tab contents
  const contents = card.querySelectorAll('.custom-tab-content');
  contents.forEach(content => content.classList.remove('active'));
  
  // Show target tab content
  const targetContent = document.getElementById(stageId + '-content-' + tabId);
  if (targetContent) {
    targetContent.classList.add('active');
  }
}
</script>""",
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
# ── Permanent Fixed Two-Column Split Panel Layout ────────────────────────────
col_left, col_right = st.columns([1.1, 2.5], gap="large")

with col_left:
    render_sidebar()

with col_right:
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
        
        # ── Smart Rerun throttle (Requirement 3) ──────────────────────────────
        if not tracker.is_paused:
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

    # State 0: Idle — clean dashboard card & custom scrollable Historical reports archive!
    else:
        # Welcome Glass Card
        st.markdown(
            """<div class="animate-in" style="margin-top: 0.5rem;">
            <div class="glass-card" style="position: relative; padding: 2.5rem !important;">
                <div style="
                position: absolute;
                top: -1px;
                left: 20px;
                right: 20px;
                height: 1px;
                background: linear-gradient(90deg, transparent, var(--primary-orange), transparent);
                "></div>
                <h2 style="font-family: 'Space Grotesk', sans-serif; font-size: 2.2rem; font-weight: 700; margin-bottom: 1.5rem; color: #fff;">
                    VibeInves<span style="color: var(--primary-orange);">TradingAgents</span>
                </h2>
                <p style="color: #ccc; font-size: 1.05rem; line-height: 1.8; margin-bottom: 2rem;">
                    欢迎使用 A 股及公募基金多智能体协同研究框架。系统集成 7 位顶级 AI 分析师（技术面、基本面、情绪、舆情、宏观流动性、政策、龙虎榜、解禁监控）的核心智慧，通过激烈的多空对抗辩论与实时风控，为您穿透市场迷雾。
                </p>
                <div style="display: flex; gap: 2.5rem; padding-top: 1.5rem; border-top: 1px solid var(--obsidian-border); margin-bottom: 1rem;">
                    <div>
                        <div style="font-family: 'JetBrains Mono', monospace; font-size: 1.3rem; font-weight: 700; color: var(--primary-orange);">7+</div>
                        <div style="font-size: 0.65rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.2rem;">Expert Agents</div>
                    </div>
                    <div>
                        <div style="font-family: 'JetBrains Mono', monospace; font-size: 1.3rem; font-weight: 700; color: var(--primary-orange);">24/7</div>
                        <div style="font-size: 0.65rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.2rem;">Autonomous Analysis</div>
                    </div>
                    <div>
                        <div style="font-family: 'JetBrains Mono', monospace; font-size: 1.3rem; font-weight: 700; color: var(--primary-orange);">A-Share</div>
                        <div style="font-size: 0.65rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.2rem;">Market Focus</div>
                    </div>
                </div>
            </div>
            </div>""",
            unsafe_allow_html=True,
        )

        # Historical Reports Archive Card in the blank zone below welcome card!
        history = get_history()
        if history:
            html_items = []
            for entry in history[:30]:  # Up to 30 history records!
                t, d = entry["ticker"], entry["date"]
                path = entry["path"]
                url = f"/?view_history={path}"
                html_items.append(
                    f"""<a href="{url}" target="_self" class="custom-history-card">
                        <span class="history-icon">📁</span>
                        <span class="history-ticker">{t}</span>
                        <span class="history-date">{d}</span>
                    </a>"""
                )
            
            st.markdown(
                f"""<div class="animate-in" style="margin-top: 1.2rem;">
                    <div class="glass-panel" style="padding: 1.8rem 1.6rem !important; border-color: rgba(255, 107, 0, 0.12) !important; box-shadow: 0 15px 40px rgba(0,0,0,0.8), inset 0 1px 1px rgba(255,255,255,0.02) !important;">
                        <div style="
                            font-family: 'Space Grotesk', sans-serif;
                            font-size: 0.8rem;
                            color: var(--primary-orange);
                            letter-spacing: 0.15em;
                            text-transform: uppercase;
                            font-weight: 700;
                            margin-bottom: 1.2rem;
                            display: flex;
                            align-items: center;
                            gap: 0.5rem;
                        ">
                            <span style="display:inline-block; width:3px; height:12px; background:var(--primary-orange); border-radius:1px;"></span>
                            📋 历史投研档案馆 Historical Reports Archive
                        </div>
                        <div style="max-height: 250px; overflow-y: auto; padding-right: 0.5rem;">
                            <div class="custom-archive-grid">
                                {"".join(html_items)}
                            </div>
                        </div>
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )

