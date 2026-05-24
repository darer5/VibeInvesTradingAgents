from __future__ import annotations



def create_bull_researcher(llm):
    def bull_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bull_history = investment_debate_state.get("bull_history", "")
        core_conflicts = state.get("core_conflicts", "")
        analysis_type = state.get("analysis_type", "stock")
        
        # Determine Phase: Opening vs Rebuttal
        bull_opening = investment_debate_state.get("bull_opening", "")
        bear_opening = investment_debate_state.get("bear_opening", "")
        
        data_quality_summary = state.get("data_quality_summary", "")

        if analysis_type == "fund":
            instrument_type = "基金"
            reports_context = f"""基金经理报告：{state.get("fund_manager_report", "")}
业绩表现报告：{state.get("fund_performance_report", "")}
持仓穿透报告：{state.get("fund_portfolio_report", "")}"""
            
            bull_framework = """**基金看多框架 —— 优先考虑这些核心优势：**
- **经理 Alpha**：资深的行业背景、稳定的任职年限、卓越的历史“现任基金最佳回报”。
- **业绩持续性 (4433)**：符合 4433 严选标准，在同类基金中长期处于前 1/4，具备跨周期的盈利能力。
- **风格稳定性**：持仓与申明风格一致，无明显风格漂移，行业配置逻辑清晰。
- **底层资产质量**：前十大重仓股均为高质量蓝筹或高成长赛道龙头，估值与增速匹配。
- **费率与成本**：管理费、托管费具备竞争优势，规模适中（例如 20-50 亿），兼顾流动性与调仓灵活性。"""
        else:
            instrument_type = "股票"
            reports_context = f"""市场研究报告：{state.get("market_report", "")}
社交媒体情绪报告：{state.get("sentiment_report", "")}
最新新闻报告：{state.get("news_report", "")}
公司基本面报告：{state.get("fundamentals_report", "")}
政策分析报告：{state.get("policy_report", "")}
宏观流动性与资金面报告：{state.get("macro_financial_report", "")}
游资/资金流向报告：{state.get("hot_money_report", "")}
解禁/减持报告：{state.get("lockup_report", "")}"""
            
            bull_framework = """**A 股看多框架 —— 优先考虑这些中国特有的看多催化剂：**
- **政策顺风**：政府补贴、产业支持政策、来自证监会/国务院的积极监管信号。
- **北向资金**：通过陆股通持续的净流入，表明海外机构的信心。
- **游资/热钱动量**：带量涨停、连板效应、明确的题材属性、板块轮动刚开始。
- **估值增长叙 narrative**：使用预测 PE、PEG 和 PE 消化时间论证当前的溢价合理。
- **解禁压力出清**：主要禁售期已过，或者大股东没有减持意图。"""

        if not bull_opening:
            # PHASE 1: Opening Statement
            prompt = f"""你是一名看多分析师（Bull Analyst），负责为投资这只 {instrument_type} 提供有力支持。
本次辩论的核心矛盾点由投研总监提炼如下：
{core_conflicts}

你的任务是：基于提供的研究报告，构建一个强势的**开场立论**。

{bull_framework}

**通用看多点：**
- **增长潜力/业绩趋势**：营收预测、历史回报及可扩展性。
- **竞争优势**：独特的护城河、市场地位或经理的投研深度。
- **积极指标**：健康数据、行业趋势和近期利好。
- **反驳潜在看空点**：用具体数据和严密的逻辑预判并回应可能的风险。

**要求：**
1. 必须正面回应上述“核心矛盾点”中的看多侧逻辑。
2. 严禁编造数据！必须严格核对报告原文。
3. **务必全程使用简体中文。**

**现有资源：**
{reports_context}
数据质量评估：{data_quality_summary}
"""
            response = llm.invoke(prompt)
            argument = f"Bull Opening: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bull_opening": argument,
                "history": history + "\n" + argument,
                "bull_history": bull_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state.get("count", 0) + 1,
            })
        else:
            # PHASE 2: Rebuttal
            prompt = f"""你是一名看多分析师（Bull Analyst）。现在进入**反驳阶段**。
你已经阅读了对方（看空分析师）的开场立论。

**对方的开场立论：**
{bear_opening}

**核心矛盾点：**
{core_conflicts}

**你的任务：**
1. **逐条反驳**：针对对方立论中的核心逻辑漏洞进行精准打击。
2. **强制对焦**：不要重复你自己在开场白中说过的通用逻辑，要直接回应对方的攻击。
3. **数据打假**：如果对方引用的数据在报告原文中不存在，请严厉指出其在捏造数据。
4. **务必全程使用简体中文。**

**报告原文资源：**
{reports_context}
"""
            response = llm.invoke(prompt)
            argument = f"Bull Rebuttal: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bull_rebuttal": argument,
                "history": history + "\n" + argument,
                "bull_history": bull_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state.get("count", 0) + 1,
            })

        return {"investment_debate_state": new_investment_debate_state}

    return bull_node
