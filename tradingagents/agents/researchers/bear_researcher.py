

def create_bear_researcher(llm):
    def bear_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bear_history = investment_debate_state.get("bear_history", "")
        core_conflicts = state.get("core_conflicts", "")
        
        # Determine Phase: Opening vs Rebuttal
        bear_opening = investment_debate_state.get("bear_opening", "")
        bull_opening = investment_debate_state.get("bull_opening", "")
        
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")
        data_quality_summary = state.get("data_quality_summary", "")

        if not bear_opening:
            # PHASE 1: Opening Statement
            prompt = f"""你是一名看空分析师（Bear Analyst），负责反对投资这只 A 股股票。
本次辩论的核心矛盾点由投研总监提炼如下：
{core_conflicts}

你的任务是：基于提供的研究报告，构建一个强势的**开场立论**。

**A 股看空框架 —— 优先考虑 these 中国特有的风险因素：**
- **政策逆风**：突发的监管打击（如行业整顿、反垄断）、证监会窗口指导（窗口指导）、全行业交易限制或政治风险信号。
- **解禁与减持**：即将到来的大规模禁售期届满、控股股东处于预披露减持窗口、股权质押平仓风险。
- **游资撤退**：涨停后放量滞涨（放量滞涨）、连板天数减少（连板断裂）、题材炒作退潮、资金流向其他板块。
- **估值泡沫**：PE 远高于 A 股成长股 30x 的锚点且 EPS 无法在 3 年内消化、PEG > 2 表明增长过热、零售驱动的投机溢价。
- **T+1 陷阱**：在大幅上涨后，今天买入的人明天才能卖出 —— 如果情绪隔夜反转或跳空低开，损失将被锁定。
- **北向撤退**：陆股通（沪/深港通）净流出信号表明海外机构正在减仓。

**通用看空点：**
- **风险与挑战**：市场饱和、财务不稳定或宏观经济威胁。
- **竞争弱点**：较弱的市场地位、创新能力下降或竞争对手的威胁。
- **负面指标**：来自财务数据、市场趋势或负面新闻的证据。
- **反驳看多点**：用具体数据揭露过度乐观的假设。
- **互动性**：以对话的方式呈现你的论点，直接回应看多分析师的观点。

**要求：**
1. 必须正面回应上述“核心矛盾点”中的看空侧逻辑。
2. 严禁编造数据！必须严格核对报告原文。
3. **务必全程使用简体中文。**

**现有资源：**
市场研究报告：{market_research_report}
社交媒体情绪报告：{sentiment_report}
最新新闻报告：{news_report}
公司基本面报告：{fundamentals_report}
政策分析报告：{policy_report}
游资/资金流向报告：{hot_money_report}
解禁/减持报告：{lockup_report}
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
                "count": investment_debate_state["count"] + 1,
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
（此处同上，省略以节省 token，Agent 已有 context）
市场报告：{market_research_report} | 基本面：{fundamentals_report} | 政策：{policy_report} | 游资：{hot_money_report}
"""
            response = llm.invoke(prompt)
            argument = f"Bear Rebuttal: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bear_rebuttal": argument,
                "history": history + "\n" + argument,
                "bear_history": bear_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state["count"] + 1,
            })

        return {"investment_debate_state": new_investment_debate_state}

    return bear_node
