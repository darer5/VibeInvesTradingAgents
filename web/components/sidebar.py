"""Sidebar: stock input, config display, and history list."""

from __future__ import annotations

import textwrap
from datetime import date

import streamlit as st

from web.history import get_history


def render_sidebar() -> None:
    """Render the sidebar with input controls and history."""

    st.markdown(
        """<div style="text-align:left; padding: 0.5rem 0 2rem;">
<div style="
font-family: 'Space Grotesk', sans-serif;
font-size: 1.6rem;
font-weight: 700;
letter-spacing: -0.04em;
line-height: 1;
">
VibeInves<span style="color: var(--primary);">TradingAgents</span>
</div>
<div style="
font-family: 'JetBrains Mono', monospace;
font-size: 0.65rem;
color: #555;
letter-spacing: 0.2em;
margin-top: 0.5rem;
text-transform: uppercase;
">
Autonomous Quant
</div>
<div style="
margin-top: 1.2rem;
font-size: 0.7rem;
color: #444;
">
by <a href="https://github.com/darer5" style="color: #666; text-decoration:none; border-bottom: 1px solid #222;">darer5</a>
</div>
</div>""",
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("#### 新建分析")

    analysis_type_label = st.radio(
        "分析类型",
        ["个股分析", "基金投研"],
        index=0,
        horizontal=True,
        key="analysis_type_selector"
    )
    analysis_type = "stock" if analysis_type_label == "个股分析" else "fund"

    ticker_label = "股票代码" if analysis_type == "stock" else "基金代码"
    ticker_placeholder = "例: 300750" if analysis_type == "stock" else "例: 000001"
    ticker_help = "输入6位A股代码" if analysis_type == "stock" else "输入6位基金代码"

    ticker = st.text_input(
        ticker_label,
        placeholder=ticker_placeholder,
        key="input_ticker",
        help=ticker_help,
    )

    trade_date = st.date_input(
        "分析日期",
        value=date.today(),
        key="input_date",
    )

    from cli.llm_config import load_providers
    providers = load_providers()
    provider_names = [p["name"] for p in providers]

    selected_llm_name = st.selectbox(
        "选择分析模型",
        options=provider_names,
        key="selected_llm_name",
        help="在'模型配置'中添加更多模型"
    )

    # Store the full provider object in session state for _build_config
    st.session_state["selected_llm"] = next((p for p in providers if p["name"] == selected_llm_name), providers[0] if providers else None)

    tracker = st.session_state.get("tracker")

    is_busy = tracker is not None and tracker.is_running

    if st.button(
        "开始分析" if not is_busy else "分析进行中...",
        use_container_width=True,
        disabled=is_busy or not ticker,
        type="primary",
    ):
        st.session_state["start_analysis"] = {
            "ticker": ticker.strip(),
            "trade_date": trade_date.strftime("%Y-%m-%d"),
            "llm_name": selected_llm_name,
            "analysis_type": analysis_type,
        }
        st.session_state["viewing_history"] = None
        st.session_state["show_llm_config"] = False

    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)

    if st.button("⚙️ 模型配置", use_container_width=True):
        st.session_state["show_llm_config"] = True
        st.session_state["viewing_history"] = None
        st.session_state["tracker"] = None
        st.session_state["show_input_view"] = False
        st.rerun()

    st.markdown("---")
    st.markdown("#### 历史记录")

    history = get_history()
    if not history:
        st.caption("暂无历史记录")
        return

    for entry in history[:20]:
        t, d = entry["ticker"], entry["date"]
        label = f"{t}  ·  {d}"
        if st.button(label, key=f"hist_{t}_{d}", use_container_width=True):
            st.session_state["viewing_history"] = entry["path"]
            st.session_state["start_analysis"] = None

    st.markdown("---")
    st.caption("⚠️ 仅供学习研究，不构成投资建议")
