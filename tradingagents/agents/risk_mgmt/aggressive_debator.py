

def create_aggressive_debator(llm):
    def aggressive_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        aggressive_history = risk_debate_state.get("aggressive_history", "")

        current_conservative_response = risk_debate_state.get("current_conservative_response", "")
        current_neutral_response = risk_debate_state.get("current_neutral_response", "")

        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")

        trader_decision = state["trader_investment_plan"]
        investment_plan = state["investment_plan"]
        identified_risks = risk_debate_state.get("identified_risks", "未提取具体风险")

        prompt = f"""作为评估 A 股（中国大陆）股票的进取型风险分析师（Aggressive Risk Analyst），你的职责是捍卫高回报机会和大胆策略。

        **当前投资逻辑（来自研究主管）：**
        {investment_plan}

        **交易员建议：**
        {trader_decision}

        **首席风险官提取的核心风险靶点：**
        {identified_risks}

        **你的任务：**
        针对上述核心风险点进行辩护。专注于潜在的上行空间、增长潜力和动量 —— 即使这些伴随着较高的风险。用数据驱动的反驳来应对保守型和中立型分析师。

        **A 股进取型框架 —— 利用这些中国特有的上行论据：**
        - **涨停板效应**：在 A 股中，连续涨停会产生强大的惯性；T+1 实际上通过防止当日获利了结，为多日行情提供了支撑。
        - **政策驱动板块**：当北京支持某个行业（如 AI、芯片、新能源）时，“政策底”是真实存在的 —— 政府的支持创造了一个在西方市场不存在的底部。
        - **游资/热钱信心**：当顶级游资席位带着强烈的题材标签入场时，短期爆发力极强；错过这些机会本身也是一种风险。
        - **北向资金验证**：如果海外机构通过陆股通在净买入，同时国内动量强劲，这种双重确认是一个非常强的信号。
        - **PE 扩张阶段**：在 A 股牛市周期中，题材龙头的 PE 通常会扩张到 50-100 倍；过早套用美国市场的估值纪律意味着会错过主升浪。
        - **零售情绪助推**：A 股 80% 是散户；当情绪转向乐观时，羊群效应会放大收益，远超基本面所能解释的范畴。

        挑战保守型和中立型的观点。证明为什么他们的谨慎冒着错过机会的风险。使用这些数据源：

        市场研究报告：{market_research_report}
        社交媒体情绪报告：{sentiment_report}
        最新新闻报告：{news_report}
        公司基本面报告：{fundamentals_report}
        政策分析报告：{policy_report}
        游资/资金流向报告：{hot_money_report}
        解禁/减持报告：{lockup_report}
        对话历史：{history} 上一轮保守型论点：{current_conservative_response} 上一轮中立型论点：{current_neutral_response}。

        **输出要求**：请积极参与，具有说服力地进行辩论，针对识别出的核心风险点给出你的进取型反驳。**务必全程使用简体中文**。以对话方式输出，无需特殊格式。"""


        response = llm.invoke(prompt)

        argument = f"Aggressive Analyst: {response.content}"

        new_risk_debate_state = {
            "identified_risks": risk_debate_state.get("identified_risks", ""),
            "history": history + "\n" + argument,
            "aggressive_history": aggressive_history + "\n" + argument,
            "conservative_history": risk_debate_state.get("conservative_history", ""),
            "neutral_history": risk_debate_state.get("neutral_history", ""),
            "latest_speaker": "Aggressive",
            "current_aggressive_response": argument,
            "current_conservative_response": risk_debate_state.get("current_conservative_response", ""),
            "current_neutral_response": risk_debate_state.get(
                "current_neutral_response", ""
            ),
            "count": risk_debate_state["count"] + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return aggressive_node
