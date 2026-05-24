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
    ("macro_financial_report", "🌐 宏观流动性"),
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

    # 顶部极高颜值的导航面包屑控制栏（消灭报告页面的死胡同设计）
    st.markdown(
        f"""<div style="display: flex; justify-content: space-between; align-items: center; margin-top: 0.5rem; margin-bottom: 0.8rem;">
            <div style="font-family: 'Space Grotesk', sans-serif; font-size: 0.76rem; color: var(--text-dim); letter-spacing: 0.08em; text-transform: uppercase; font-weight:600;">
                📂 历史投研档案 / 报告详情 Report View
            </div>
            <a href="/?reset=1" target="_self" class="custom-back-btn">
                <span>↩️ 返回控制台 Back to Dashboard</span>
            </a>
        </div>""",
        unsafe_allow_html=True,
    )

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

    # ── High-Fidelity Custom Grid for drill-down ──────────────────────────────
    is_fund = "fund_manager_report" in final_state or "fund_performance_report" in final_state
    
    if is_fund:
        analyst_stages = [
            ("fund_manager", "基金经理", "fund_manager_report"),
            ("fund_performance", "业绩表现", "fund_performance_report"),
            ("fund_portfolio", "持仓穿透", "fund_portfolio_report"),
        ]
        post_stages = [
            ("quality_gate", "质量门控", "data_quality_summary"),
            ("trader", "交易决策", "trader_investment_decision"),
            ("risk", "风控评估", "risk_debate_state"),
            ("pm", "最终决策", "investment_plan"),
        ]
    else:
        analyst_stages = [
            ("market", "技术分析", "market_report"),
            ("social", "舆情情绪", "sentiment_report"),
            ("news", "新闻舆情", "news_report"),
            ("fundamentals", "基本面", "fundamentals_report"),
            ("policy", "政策分析", "policy_report"),
            ("macro_financial", "宏观流动性", "macro_financial_report"),
            ("hot_money", "游资追踪", "hot_money_report"),
            ("lockup", "解禁监控", "lockup_report"),
        ]
        post_stages = [
            ("quality_gate", "质量门控", "data_quality_summary"),
            ("debate", "多空辩论", "investment_debate_state"),
            ("trader", "交易决策", "trader_investment_decision"),
            ("risk", "风控评估", "risk_debate_state"),
            ("pm", "最终决策", "investment_plan"),
        ]

    # Render Core Analyst Cluster using JS trigger cards
    st.markdown(
        '<div style="margin: 0.5rem 0 0.8rem; font-family: \'Space Grotesk\', sans-serif; font-size: 0.72rem; color: var(--text-dim); letter-spacing: 0.15em; text-transform: uppercase; font-weight: 600;">Core Analyst Cluster</div>',
        unsafe_allow_html=True,
    )
    
    analyst_htmls = []
    for stage_id, name, key in analyst_stages:
        has_data = bool(final_state.get(key))
        status = "done" if has_data else "pending"
        selected_class = "selected" if stage_id == "pm" else ""
        
        analyst_htmls.append(
            f"""<a href="javascript:void(0);" target="_self" onclick="switchDrilldownStage('{stage_id}')" id="node-card-{stage_id}" class="custom-analyst-card status-{status} {selected_class}">
                <div class="status-dot"></div>
                <div class="card-title">{name}</div>
            </a>"""
        )
    st.markdown(
        f'<div class="custom-analyst-grid">{"".join(analyst_htmls)}</div>',
        unsafe_allow_html=True,
    )

    # Render Synthesis & Validation using JS trigger cards
    st.markdown(
        '<div style="margin: 1.8rem 0 0.8rem; font-family: \'Space Grotesk\', sans-serif; font-size: 0.72rem; color: var(--text-dim); letter-spacing: 0.15em; text-transform: uppercase; font-weight: 600;">Synthesis & Validation</div>',
        unsafe_allow_html=True,
    )
    
    post_htmls = []
    for stage_id, name, key in post_stages:
        has_data = bool(final_state.get(key))
        status = "done" if has_data else "pending"
        selected_class = "selected" if stage_id == "pm" else ""
        
        post_htmls.append(
            f"""<a href="javascript:void(0);" target="_self" onclick="switchDrilldownStage('{stage_id}')" id="node-card-{stage_id}" class="custom-analyst-card status-{status} {selected_class}">
                <div class="status-dot"></div>
                <div class="card-title">{name}</div>
            </a>"""
        )
    
    st.markdown(
        f'<div class="{"custom-post-grid" if len(post_stages) == 5 else "custom-analyst-grid"}">{"".join(post_htmls)}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ── Render Drill-down Report detail panels (One-time render for Zero-Delay Switch) ──────────────────
    all_stages = analyst_stages + post_stages
    
    for stage_id, name, key in all_stages:
        content = final_state.get(key, "")
        active_class = "active" if stage_id == "pm" else ""
        
        # Open wrap panel
        st.markdown(f'<div id="report-card-{stage_id}" class="custom-drilldown-card {active_class}">', unsafe_allow_html=True)
        
        if not content:
            st.markdown(
                f"""<div class="glass-card" style="padding: 2.5rem 1.5rem !important; border-color: rgba(255,255,255,0.03) !important;">
                    <div style="font-family: 'Space Grotesk', sans-serif; font-size: 1.2rem; font-weight:600; color:var(--text-dim);">
                        📭 智能体 [{name}] 在本次分析中未生成报告。
                    </div>
                </div>""",
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""<div style="
                    font-family: 'Space Grotesk', sans-serif; 
                    font-size: 1.3rem; 
                    font-weight: 700; 
                    color: #fff;
                    margin-bottom: 1.2rem;
                    display: flex;
                    align-items: center;
                    gap: 0.6rem;
                ">
                    <span style="display:inline-block; width:4px; height:18px; background:linear-gradient(to bottom, var(--primary-orange), #ff8c42); border-radius:2px;"></span>
                    {name} 研报追踪
                </div>""",
                unsafe_allow_html=True
            )
            
            # Special structured rendering for debate/risk etc. using HTML Tab markup operated via JS
            if stage_id == "debate":
                st.markdown(
                    f"""<div class="custom-tab-container">
                        <div class="custom-tab-header">
                            <button class="custom-tab-btn active" onclick="switchSubTab(event, 'debate', 'bull')">🔥 多方论证</button>
                            <button class="custom-tab-btn" onclick="switchSubTab(event, 'debate', 'bear')">❄️ 空方辩驳</button>
                            <button class="custom-tab-btn" onclick="switchSubTab(event, 'debate', 'judge')">👔 研究经理终审</button>
                        </div>
                        
                        <div class="custom-tab-content active" id="debate-content-bull">
                            {_strip_think(content.get("bull_history", "") or "无数据")}
                        </div>
                        <div class="custom-tab-content" id="debate-content-bear">
                            {_strip_think(content.get("bear_history", "") or "无数据")}
                        </div>
                        <div class="custom-tab-content" id="debate-content-judge">
                            {_strip_think(content.get("judge_decision", "") or "无数据")}
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
                    
            elif stage_id == "risk":
                st.markdown(
                    f"""<div class="custom-tab-container">
                        <div class="custom-tab-header">
                            <button class="custom-tab-btn active" onclick="switchSubTab(event, 'risk', 'agg')">🔥 激进风控</button>
                            <button class="custom-tab-btn" onclick="switchSubTab(event, 'risk', 'con')">❄️ 保守风控</button>
                            <button class="custom-tab-btn" onclick="switchSubTab(event, 'risk', 'neu')">⚖️ 中性风控</button>
                            <button class="custom-tab-btn" onclick="switchSubTab(event, 'risk', 'rj')">🛡️ 终审风控决策</button>
                        </div>
                        
                        <div class="custom-tab-content active" id="risk-content-agg">
                            {_strip_think(content.get("aggressive_history", "") or "无数据")}
                        </div>
                        <div class="custom-tab-content" id="risk-content-con">
                            {_strip_think(content.get("conservative_history", "") or "无数据")}
                        </div>
                        <div class="custom-tab-content" id="risk-content-neu">
                            {_strip_think(content.get("neutral_history", "") or "无数据")}
                        </div>
                        <div class="custom-tab-content" id="risk-content-rj">
                            {_strip_think(content.get("judge_decision", "") or "无数据")}
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
            
            else:
                # Ordinary markdown reports
                st.markdown(
                    f"""<div class="glass-card animate-in" style="
                        padding: 2.2rem !important;
                        border-color: rgba(255, 107, 0, 0.12) !important;
                        box-shadow: 0 10px 40px rgba(0,0,0,0.8), 0 0 20px rgba(255, 107, 0, 0.03) !important;
                    ">
                        {_strip_think(str(content))}
                    </div>""",
                    unsafe_allow_html=True
                )
                
        # Close wrap panel
        st.markdown('</div>', unsafe_allow_html=True)
