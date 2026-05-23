"""Render the completed analysis report with expandable sections and PDF download."""

from __future__ import annotations

import re
import textwrap
from typing import Any

import streamlit as st

from web.pdf_export import generate_pdf


def _strip_think(text: str) -> str:
    return re.sub(r"<think>.*?</think>\s*", "", text, flags=re.DOTALL).strip()


def _signal_style(signal: str) -> tuple[str, str]:
    s = signal.upper()
    if s == "FUND":
        return "#8b5cf6", "基金" # Purple for fund
    if "BUY" in s or "买入" in s or "增持" in s:
        return "#22c55e", "买入"
    if "SELL" in s or "卖出" in s or "减持" in s:
        return "#ef4444", "卖出"
    return "#fbbf24", "持有"


_ANALYST_SECTIONS = [
    ("market_report", "📊 技术分析"),
    ("sentiment_report", "💬 市场情绪"),
    ("news_report", "📰 新闻舆情"),
    ("fundamentals_report", "📋 基本面"),
    ("policy_report", "🏛️ 政策分析"),
    ("hot_money_report", "🔥 游资追踪"),
    ("lockup_report", "🔒 解禁/减持"),
    ("fund_manager_report", "👨‍💼 基金经理"),
    ("fund_performance_report", "📈 业绩表现"),
    ("fund_portfolio_report", "🔍 持仓穿透"),
]


def render_report(
    final_state: dict[str, Any],
    ticker: str,
    trade_date: str,
    signal: str,
    elapsed: float | None = None,
) -> None:
    """Render the full analysis report."""

    color, cn_signal = _signal_style(signal)

    stats_html = ""
    if elapsed is not None:
        m, s = divmod(int(elapsed), 60)
        stats_html = f'<div style="font-family: \'JetBrains Mono\', monospace; font-size:0.8rem; color:#666; letter-spacing:0.1em; margin-top:0.8rem;">COMPLETED IN {m}:{s:02d}</div>'

    st.markdown(
        f"""<div class="glass-card animate-in" style="
position: relative;
overflow: hidden;
margin: 1rem 0 3rem;
padding: 3.5rem 2rem;
text-align: center;
">
<!-- Background Glow -->
<div style="
position: absolute;
top: 50%;
left: 50%;
transform: translate(-50%, -50%);
width: 300px;
height: 300px;
background: {color};
filter: blur(120px);
opacity: 0.1;
z-index: -1;
"></div>

<div style="font-family: 'JetBrains Mono', monospace; font-size:0.8rem; color:var(--text-dim); letter-spacing:0.4em; text-transform:uppercase;">
Final Decision Signal
</div>

<div style="
font-family: 'Space Grotesk', sans-serif;
font-size: 5.5rem;
font-weight: 700;
color: {color};
line-height: 1.1;
margin: 0.5rem 0;
letter-spacing: -0.05em;
text-shadow: 0 0 30px {color}44;
">
{signal.upper()}
</div>

<div style="
font-family: 'Space Grotesk', sans-serif;
font-size: 1.4rem;
font-weight: 500;
color: var(--text-main);
margin-top: 0.5rem;
">
{ticker} <span style="color: #444; margin: 0 0.5rem;">/</span> {trade_date}
</div>

{stats_html}
</div>""",
        unsafe_allow_html=True,
    )
    st.caption("⚠️ 本报告由 AI 自动生成，仅供学习研究，不构成投资建议。")

    col_pdf, col_spacer = st.columns([1, 3])
    with col_pdf:
        pdf_bytes = generate_pdf(final_state, ticker, trade_date, signal)
        st.download_button(
            "📥 下载 PDF 报告",
            data=pdf_bytes,
            file_name=f"VibeInvesTradingAgents_{ticker}_{trade_date}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    st.markdown("---")

    inv_plan = final_state.get("investment_plan", "")
    if inv_plan:
        st.markdown("### 👔 最终投资建议")
        st.markdown(_strip_think(str(inv_plan)))
        st.markdown("---")

    st.markdown("### 📊 分析师报告")

    for key, title in _ANALYST_SECTIONS:
        content = final_state.get(key, "")
        if not content:
            continue
        with st.expander(title, expanded=False):
            st.markdown(_strip_think(str(content)))

    debate = final_state.get("investment_debate_state")
    if debate and isinstance(debate, dict):
        st.markdown("### ⚔️ 多空辩论")
        tab_bull, tab_bear, tab_judge = st.tabs(["多方", "空方", "研究经理"])
        with tab_bull:
            st.markdown(_strip_think(debate.get("bull_history", "") or "无数据"))
        with tab_bear:
            st.markdown(_strip_think(debate.get("bear_history", "") or "无数据"))
        with tab_judge:
            st.markdown(_strip_think(debate.get("judge_decision", "") or "无数据"))

    trader_decision = final_state.get("trader_investment_decision", "")
    if trader_decision:
        with st.expander("💹 交易员决策", expanded=False):
            st.markdown(_strip_think(str(trader_decision)))

    risk = final_state.get("risk_debate_state")
    if risk and isinstance(risk, dict):
        st.markdown("### 🛡️ 风控评估")
        tab_agg, tab_con, tab_neu, tab_rj = st.tabs(["激进", "保守", "中性", "风控决策"])
        with tab_agg:
            st.markdown(_strip_think(risk.get("aggressive_history", "") or "无数据"))
        with tab_con:
            st.markdown(_strip_think(risk.get("conservative_history", "") or "无数据"))
        with tab_neu:
            st.markdown(_strip_think(risk.get("neutral_history", "") or "无数据"))
        with tab_rj:
            st.markdown(_strip_think(risk.get("judge_decision", "") or "无数据"))

    dqs = final_state.get("data_quality_summary", "")
    if dqs:
        with st.expander("✅ 数据质量", expanded=False):
            st.markdown(str(dqs))
