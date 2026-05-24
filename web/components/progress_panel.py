"""Real-time progress display for the analysis pipeline."""

from __future__ import annotations

import textwrap

import streamlit as st

from web.progress import PIPELINE_STAGES, ProgressTracker


def _status_badge(status: str) -> str:
    if status == "done":
        return '<div style="width:10px; height:10px; background:#22c55e; border-radius:50%; display:inline-block; box-shadow: 0 0 8px #22c55e;"></div>'
    if status == "active":
        return '<div style="width:10px; height:10px; background:#ff5a1f; border-radius:50%; display:inline-block; box-shadow: 0 0 10px #ff5a1f; animation: pulse 1.5s infinite;"></div>'
    return '<div style="width:10px; height:10px; border:1px solid #333; border-radius:50%; display:inline-block;"></div>'


def _format_time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    return f"{m}:{s:02d}"


def render_progress(tracker: ProgressTracker) -> None:
    """Render the pipeline progress panel with interactive node details."""
    import streamlit as st # Ensure imported

    st.markdown(
        f"""<style>
@keyframes pulse {{
0% {{ transform: scale(1); opacity: 1; }}
50% {{ transform: scale(1.3); opacity: 0.7; }}
100% {{ transform: scale(1); opacity: 1; }}
}}
</style>
<div class="glass-panel animate-in" style="margin-bottom: 1.5rem; padding-bottom: 0.5rem;">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
<div>
<div style="font-family: 'Space Grotesk', sans-serif; font-size: 1.5rem; font-weight: 700; color: var(--text-main);">
分析引擎运行中 ({'个股' if tracker.analysis_type == 'stock' else '基金'})
</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; color: var(--primary); letter-spacing: 0.1em; margin-top: 0.2rem;">
TICKER: {tracker.ticker}
</div>
</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 1.2rem; font-weight: 700; color: #555;">
{_format_time(tracker.elapsed)}
</div>
</div>""",
        unsafe_allow_html=True,
    )

    stages = tracker.stages
    valid_stage_ids = {s["id"] for s in stages}
    completed = sum(1 for sid in tracker.completed_stages if sid in valid_stage_ids)
    total = len(stages)
    pct = completed / total if total else 0
    pct = min(1.0, max(0.0, pct))
    st.progress(pct)
    st.markdown(
        f"""<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; color: #555; text-align: right; margin-top: 0.5rem;">
PIPELINE STABILITY: OPTIMAL | {completed}/{total} STAGES COMPLETE
</div>""",
        unsafe_allow_html=True,
    )



    # 1. FIX: Dynamically split stages: Analysts vs Synthesis (A-stock now has 8 analysts)
    if tracker.analysis_type == "fund":
        analyst_stages = stages[:3]
        post_stages = stages[3:]
    else:
        analyst_stages = stages[:8]  # Fixed index to include lockup (8th node)
        post_stages = stages[8:]

    # 2. Render Core Analyst Cluster using custom HTML grid
    st.markdown(
        '<div style="margin: 1.8rem 0 0.8rem; font-family: \'Space Grotesk\', sans-serif; font-size: 0.72rem; color: var(--text-dim); letter-spacing: 0.15em; text-transform: uppercase; font-weight: 600;">Core Analyst Cluster</div>',
        unsafe_allow_html=True,
    )

    # Calculate selected stage ahead of time to style selected cards
    selected_stage_id = st.session_state.get("selected_stage_id")
    if not selected_stage_id or selected_stage_id not in valid_stage_ids:
        if tracker.current_stage and tracker.current_stage in valid_stage_ids:
            selected_stage_id = tracker.current_stage
        else:
            for s in reversed(stages):
                if s["id"] in tracker.stage_reports:
                    selected_stage_id = s["id"]
                    break

    analyst_htmls = []
    for stage in analyst_stages:
        status = tracker.stage_status(stage["id"])
        is_selected = (stage["id"] == selected_stage_id)
        selected_class = "selected" if is_selected else ""
        url = f"/?selected_stage={stage['id']}"
        
        analyst_htmls.append(
            f"""<a href="{url}" target="_self" class="custom-analyst-card status-{status} {selected_class}">
                <div class="status-dot"></div>
                <div class="card-title">{stage['name']}</div>
            </a>"""
        )
        
    st.markdown(
        f'<div class="custom-analyst-grid">{"".join(analyst_htmls)}</div>',
        unsafe_allow_html=True,
    )

    # Render Synthesis & Validation using custom HTML grid
    st.markdown(
        '<div style="margin: 1.8rem 0 0.8rem; font-family: \'Space Grotesk\', sans-serif; font-size: 0.72rem; color: var(--text-dim); letter-spacing: 0.15em; text-transform: uppercase; font-weight: 600;">Synthesis & Validation</div>',
        unsafe_allow_html=True,
    )

    post_htmls = []
    for stage in post_stages:
        status = tracker.stage_status(stage["id"])
        is_selected = (stage["id"] == selected_stage_id)
        selected_class = "selected" if is_selected else ""
        url = f"/?selected_stage={stage['id']}"
        
        post_htmls.append(
            f"""<a href="{url}" target="_self" class="custom-analyst-card status-{status} {selected_class}">
                <div class="status-dot"></div>
                <div class="card-title">{stage['name']}</div>
            </a>"""
        )
        
    st.markdown(
        f'<div class="custom-post-grid">{"".join(post_htmls)}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # Super-premium KPI dashboard layout
    st.markdown(
        f"""<div class="custom-stats-grid">
            <div class="custom-stat-card">
                <div class="stat-label">LLM Calls</div>
                <div class="stat-value">{tracker.llm_calls}</div>
            </div>
            <div class="custom-stat-card">
                <div class="stat-label">Tool Calls</div>
                <div class="stat-value">{tracker.tool_calls}</div>
            </div>
            <div class="custom-stat-card">
                <div class="stat-label">Tokens In</div>
                <div class="stat-value">{tracker.tokens_in:,}</div>
            </div>
            <div class="custom-stat-card">
                <div class="stat-label">Tokens Out</div>
                <div class="stat-value">{tracker.tokens_out:,}</div>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

    if tracker.error:
        st.error(f"错误: {tracker.error}")

    # 3. Dynamic Selection logic (Fall back to current active or last completed stage if none selected)
    selected_stage_id = st.session_state.get("selected_stage_id")
    
    if not selected_stage_id or selected_stage_id not in valid_stage_ids:
        # Default fallback chain: active stage -> last completed stage
        if tracker.current_stage and tracker.current_stage in valid_stage_ids:
            selected_stage_id = tracker.current_stage
        else:
            for s in reversed(stages):
                if s["id"] in tracker.stage_reports:
                    selected_stage_id = s["id"]
                    break

    selected_stage = next((s for s in stages if s["id"] == selected_stage_id), None)
    
    if selected_stage:
        stage_id = selected_stage["id"]
        stage_name = selected_stage["name"]
        status = tracker.stage_status(stage_id)
        
        # Hardcoded complete specifications of stage logic definitions (Requirement 4)
        stage_logics = {
            "market": "📈 **技术分析逻辑**：深度剖析目标股票的多周期日K线、移动平均线系统及核心量化指标（如 MACD, RSI, KDJ, BOLL 等），识别价格强支撑与强阻力区间，客观测度当前趋势动量与超买超卖状态，判断价格的技术面安全边际。",
            "social": "💬 **情绪分析逻辑**：实时抓取以雪球、东方财富股吧及主流财经自媒体为核心的投资者讨论文本。通过自然语言处理情感分类模型，计算全网情绪多空极值与恐慌/贪婪指数，揭示市场潜在的非理性偏好与筹码博弈动量。",
            "news": "📰 **新闻舆情逻辑**：全天候检索权威财经媒体和证券监管部门发布的最新政策新闻、行业重大事件、公司公告及负面报道。基于大语言模型结构化提炼舆情风险因子与利好驱动事件，评估其对股价的边际冲击效应。",
            "fundamentals": "📋 **基本面分析逻辑**：透视公司近几期公开财务报表（重点解剖三张表：资产负债表、利润表、现金流量表）。重点审查营业收入复合增长率、扣非后净利润表现、销售净利率、ROE 及有息负债率等核心数据，定量分析企业长期核心竞争壁垒与盈利健康程度。",
            "policy": "🏛️ **政策分析逻辑**：梳理与行业息息相关的产业宏观调控、行业牌照壁垒、反垄断或税收扶持等政策文件。由政策分析师深度研读，研判监管趋向并评定红利等级或合规风险对上市公司业务板块的中长期影响。",
            "macro_financial": "🌐 **宏观流动性分析逻辑**：全面监控央行公开市场逆回购与 MLF 操作、社融与信贷增速、M1/M2 剪刀差、中美国债利差等宏观数据。定量输出【流动性综合评分】，为系统制定大类仓位规模提供核心流动性安全垫。",
            "hot_money": "🔥 **游资追踪逻辑**：穿透每日交易所公开披露的龙虎榜席位。量化分析游资常用营业部的席位净买入额、题材题材跟风资金、主力大单净流入流出趋势以及封板比率，精准刻画当下主力热钱的博弈温度。",
            "lockup": "🔒 **解禁监控逻辑**：全面追踪目标公司未来 12 个月内的限售股解禁日期、解禁股份占总股本及流通盘比例、股权质押的警戒线与平仓线分布、以及控股股东减持计划预披露，防范二级市场筹码供给暴增导致的流动性踩踏风险。",
            "quality_gate": "✅ **质量门控逻辑**：针对前序 8 位分析师编写的投研产出执行严苛的过滤。硬检查排除“空报告”、“字符过短”、“数据严重缺失”等低劣状态；LLM 复审交叉印证数据真实性。对未通过数据予以过滤或发出警示，实现投研源头数据的清洗与质量卡门。",
            "debate": "⚔️ **多空辩论逻辑**：召集看多方与看空方智能体针对前序研究报告的核心争议点展开激烈的两轮立论与辩驳。辩论双方必须严格基于客观事实构建攻击与防御叙事，以辩论赛的结构充分挖掘标的被掩盖的隐性投资价值与潜在估值陷阱。",
            "trader": "💹 **交易决策逻辑**：模拟资深证券投资经理，吸纳多空双方辩论产出的论点冲突。依据市场核心矛盾点和多空妥协区间，计算明确的多空盈亏比和安全边际，最终制定包含具体建仓价格、交易策略在内的规范化交易计划书。",
            "risk": "🛡️ **风控评估逻辑**：召集激进、中性、保守三名风控质检员对交易员拟订的交易计划书执行极端压力测试。综合评估黑天鹅政策、大盘系统性风险与个股流动性突变，下达风控否决、修正或限制性仓位建言。",
            "pm": "👔 **最终决策逻辑**：投资总监（PM）统领全局决策。将风控评估报告、辩论纪要与宏观流动性定量得分有机整合，**强力启动【宏观流动性风险补偿阀】**（按流动性松紧限制持仓最高比例，上限 80%，下限 30%），输出终审交易指令与具体的配置比例。",
            "fund_manager": "👨💼 **基金经理逻辑**：多维度分析基金经理的从业总年限、历史管理总规模、在当前基金的任职长短，以及其在不同市场牛熊周期下的最大回撤控制水平，刻画经理个人的主动阿尔法获取能力。",
            "fund_performance": "📈 **业绩表现逻辑**：基于中国基金行业特有的 4433 严选评估标准。从短期、中期（1年/2年/3年）以及长期维度，穿透分析基金的历史绝对收益率与同类排名分位数，判断其历史超额收益的稳定性。",
            "fund_portfolio": "🔍 **持仓穿透逻辑**：深入透视基金最新披露的前十大重仓股底层资产。计算重仓股的平均市盈率、PEG 及行业分散度，识别是否存在风格漂移、抱团泡沫或底层持仓暴雷隐患，做到底层持仓的清晰穿透。",
        }
        
        logic_text = stage_logics.get(stage_id, "暂无该阶段分析逻辑描述。")
        
        if status == "done":
            report_content = tracker.stage_reports.get(stage_id, "报告生成完成，但内容为空。")
            with st.expander(f"🔍 节点报告: {stage_name} (已完成) — [点击其他节点可切换展示]", expanded=True):
                st.markdown(report_content[:5000])
        elif status == "active":
            with st.expander(f"⏳ 节点状态: {stage_name} (正在分析中...) — [点击其他节点可查看其分析逻辑]", expanded=True):
                st.info(f"智能体 **{stage_name}** 正在深度研读并输出投研报告中，请稍候...\n\n---\n\n**本步骤分析逻辑与方法论预热**：\n{logic_text}")
        else: # pending
            with st.expander(f"📄 节点逻辑: {stage_name} (未开始) — [本步骤未启动，可预先查看其分析逻辑]", expanded=True):
                st.warning(f"该节点尚未启动分析。系统将在图流程流转到该分析师步骤时自动将其激活并输入数据。\n\n---\n\n**本步骤分析逻辑与方法论介绍**：\n{logic_text}")
