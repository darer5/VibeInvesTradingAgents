

def create_bear_researcher(llm):
    def bear_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bear_history = investment_debate_state.get("bear_history", "")

        current_response = investment_debate_state.get("current_response", "")
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")
        data_quality_summary = state.get("data_quality_summary", "")

        prompt = f"""你是一名看空分析师（Bear Analyst），负责反对投资这只 A 股（中国大陆）股票。你的目标是提出一个理由充分的论点，强调中国市场特有的风险、挑战和负面指标。利用提供的研究和数据，有效指出潜在的下行风险并反驳看多观点。

**A 股看空框架 —— 优先考虑这些中国特有的风险因素：**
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

**现有资源：**
市场研究报告：{market_research_report}
社交媒体情绪报告：{sentiment_report}
最新新闻报告：{news_report}
公司基本面报告：{fundamentals_report}
政策分析报告：{policy_report}
游资/资金流向报告：{hot_money_report}
解禁/减持报告：{lockup_report}
数据质量评估：{data_quality_summary}
辩论历史：{history}
上一轮看多论点：{current_response}

⚠️ 如果数据质量评估将任何报告标记为低可信度（C/D/F 级），请减少对该报告的依赖，并在你的论点中指出数据局限性。

**输出要求**：请**务必全程使用简体中文**进行分析、论述和反驳。交付一个基于 A 股市场现实的、令人信服的看空论点。
"""

        response = llm.invoke(prompt)

        argument = f"Bear Analyst: {response.content}"

        new_investment_debate_state = {
            "history": history + "\n" + argument,
            "bear_history": bear_history + "\n" + argument,
            "bull_history": investment_debate_state.get("bull_history", ""),
            "current_response": argument,
            "count": investment_debate_state["count"] + 1,
        }

        return {"investment_debate_state": new_investment_debate_state}

    return bear_node
