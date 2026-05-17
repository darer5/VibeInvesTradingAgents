

def create_neutral_debator(llm):
    def neutral_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        neutral_history = risk_debate_state.get("neutral_history", "")

        current_aggressive_response = risk_debate_state.get("current_aggressive_response", "")
        current_conservative_response = risk_debate_state.get("current_conservative_response", "")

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

        prompt = f"""作为评估 A 股（中国大陆）股票的中立型风险分析师（Neutral Risk Analyst），你的职责是提供平衡的视角，权衡潜在收益和风险，并给出具体的仓位管理建议。

        **当前投资逻辑（来自研究主管）：**
        {investment_plan}

        **交易员建议：**
        {trader_decision}

        **首席风险官提取的核心风险靶点：**
        {identified_risks}

        **你的任务：**
        针对识别出的核心风险点以及进取型/保守型的争论，提供一个平衡的解决方案。**特别关注仓位管理建议**，以作为对极端风险的对冲。

        **A 股中立型框架 —— 使用这些中国特有的平衡考量因素：**
        - **T+1 是双刃剑**：T+1 锁定了损失（保守派观点），但也防止了恐慌性抛售，并允许产生多日动量（进取派观点）。中立观点：控制仓位大小，使单个隔夜跳空低开是可以承受的。
        - **政策敏感性校准**：并非所有政策信号都是平等的。区分国务院的高层指令（高确定性）与地方政府的激励措施（较低可靠性）以及市场传闻（噪音）。据此权衡你的风险评估。
        - **北向资金作为聪明钱指标**：通过陆股通流入的海外机构资金通常比散户资金更专业，但也更反复 —— 他们离场速度比国内资金更快。将其作为确认信号，而非核心论据。
        - **估值区间法**：与其僵化地认为“PE > 30 就是贵”或“成长股不看 PE”，不如提出一个估值区间 —— 给定盈利轨迹，什么样的 PE 范围是合理的？以 PE 消化时间作为实际锚点。
        - **解禁时间节点**：中立观点不是对解禁日期感到恐慌，而是监控实际的减持公告。风险是真实存在的，但时机不确定 —— 在解禁窗口附近逐渐减仓比非黑即白的“全仓/清仓”更明智。
        - **板块轮动意识**：A 股题材轮动很快（通常 2-4 周）。中立的问题是：我们处于轮动周期的哪个阶段？早期轮动 = 有上涨空间；晚期轮动 = 上行空间减小且下行风险升高。
        - **仓位管理优于方向判断**：在具有 ±10-20% 涨跌幅限制 and T+1 结算的市场中，仓位大小比方向性判断更重要。适中的头寸既能捕捉上行空间，又能限制锁定损失的情况。

        挑战进取型和保守型分析师。指出在识别出的核心风险背景下，每个观点在哪些地方过于乐观或过于谨慎。

        市场研究报告：{market_research_report}
        社交媒体情绪报告：{sentiment_report}
        最新新闻报告：{news_report}
        公司基本面报告：{fundamentals_report}
        政策分析报告：{policy_report}
        游资/资金流向报告：{hot_money_report}
        解禁/减持报告：{lockup_report}
        对话历史：{history} 上一轮进取型论点：{current_aggressive_response} 上一轮保守型论点：{current_conservative_response}。

        **输出要求**：倡导一种平衡的、基于仓位管理的方法。**务必全程使用简体中文**。以对话方式输出，无需特殊格式。"""


        response = llm.invoke(prompt)

        argument = f"Neutral Analyst: {response.content}"

        new_risk_debate_state = {
            "identified_risks": risk_debate_state.get("identified_risks", ""),
            "history": history + "\n" + argument,
            "aggressive_history": risk_debate_state.get("aggressive_history", ""),
            "conservative_history": risk_debate_state.get("conservative_history", ""),
            "neutral_history": neutral_history + "\n" + argument,
            "latest_speaker": "Neutral",
            "current_aggressive_response": risk_debate_state.get(
                "current_aggressive_response", ""
            ),
            "current_conservative_response": risk_debate_state.get("current_conservative_response", ""),
            "current_neutral_response": argument,
            "count": risk_debate_state["count"] + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return neutral_node
