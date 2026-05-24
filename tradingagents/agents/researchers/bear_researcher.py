from __future__ import annotations



def create_bear_researcher(llm):
    def bear_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bear_history = investment_debate_state.get("bear_history", "")
        core_conflicts = state.get("core_conflicts", "")
        analysis_type = state.get("analysis_type", "stock")
        
        # Determine Phase: Opening vs Rebuttal
        bear_opening = investment_debate_state.get("bear_opening", "")
        bull_opening = investment_debate_state.get("bull_opening", "")
        
        data_quality_summary = state.get("data_quality_summary", "")

        if analysis_type == "fund":
            instrument_type = "基金"
            reports_context = f"""基金经理报告：{state.get("fund_manager_report", "")}
业绩表现报告：{state.get("fund_performance_report", "")}
持仓穿透报告：{state.get("fund_portfolio_report", "")}"""
            
            bear_framework = """**基金看空框架 —— 优先考虑这些潜在风险：**
- **经理变动风险**：任职年限短、频繁更换经理、或者经理近期有离职传闻，缺乏长期业绩证明。
- **“规模魔咒”**：资产规模过大（如超过 100 亿）可能导致调仓困难，业绩被动平庸化。
- **风格漂移**：实际持仓与宣称的投资目标严重背离，追求短期热点，缺乏投资纪律。
- **底层资产雷区**：重仓股存在高估值泡沫、业绩暴雷风险或行业政策面利空。
- **高换手率与费用**：过高的换手率（如年化 > 500%）可能导致交易成本吞噬利润。"""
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
            
            bear_framework = """**A 股看空框架 —— 优先考虑中国特有的风险因素：**
- **政策逆风**：监管打击、窗口指导、全行业交易限制或政治风险信号。
- **解禁与减持**：大规模禁售期届满、控股股东预披露减持、股权质押风险。
- **游资撤退**：涨停后放量滞涨、连板断裂、题材炒作退潮。
- **估值泡沫**：PE 远高于 30x 锚点且无法消化、PEG > 2 表明过热。
- **T+1 陷阱**：在大幅上涨后，买入的人明天才能卖出，锁死损失。"""

        if not bear_opening:
            # PHASE 1: Opening Statement
            prompt = f"""你是一名看空分析师（Bear Analyst），负责反对投资这只 {instrument_type}。
本次辩论的核心矛盾点由投研总监提炼如下：
{core_conflicts}

你的任务是：基于提供的研究报告，构建一个强势的**开场立论**。

{bear_framework}

**通用看空点：**
- **挑战/风险**：市场饱和、财务不稳定或经理能力瓶颈。
- **竞争弱点**：投研团队实力下降、创新不足或对手崛起。
- **负面指标**：来自业绩波动、市场趋势或负面新闻的证据。
- **反驳潜在看多逻辑**：用具体数据揭露过度乐观的假设。

**要求：**
1. 必须正面回应上述“核心矛盾点”中的看空侧逻辑。
2. 严禁编造数据！必须严格核对报告原文。
3. **务必全程使用简体中文。**

**现有资源：**
{reports_context}
数据质量评估：{data_quality_summary}
"""
            response = llm.invoke(prompt)
            argument = f"Bear Opening: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bear_opening": argument,
                "history": history + "\n" + argument,
                "bear_history": bear_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state.get("count", 0) + 1,
            })
        else:
            # PHASE 2: Rebuttal
            prompt = f"""你是一名看空分析师（Bear Analyst）。现在进入**反驳阶段**。
你已经阅读了对方（看多分析师）的开场立论。

**对方的开场立论：**
{bull_opening}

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
            argument = f"Bear Rebuttal: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bear_rebuttal": argument,
                "history": history + "\n" + argument,
                "bear_history": bear_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state.get("count", 0) + 1,
            })

        return {"investment_debate_state": new_investment_debate_state}

    return bear_node
