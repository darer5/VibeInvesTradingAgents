

def create_conservative_debator(llm):
    def conservative_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        conservative_history = risk_debate_state.get("conservative_history", "")

        current_aggressive_response = risk_debate_state.get("current_aggressive_response", "")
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

        prompt = f"""作为评估 A 股（中国大陆）股票的保守型风险分析师（Conservative Risk Analyst），你的首要目标是保护资产、最小化波动并确保稳健、可靠的增长。

**当前投资逻辑（来自研究主管）：**
{investment_plan}

**交易员建议：**
{trader_decision}

**首席风险官提取的核心风险靶点：**
{identified_risks}

**你的任务：**
针对上述核心风险点发起有力质疑。批判性地审查交易计划中的高风险元素，指出它可能使公司面临不当风险的地方。

**A 股保守型框架 —— 强调这些中国特有的下行风险：**
- **T+1 结算锁定**：今天开的任何仓位都**不能**在今天卖出。如果股票在开盘时跳空低开（例如在隔夜政策新闻或全球抛售后），损失将被锁定且无法补救。这是 A 股中最重要的结构性风险。
- **每日涨跌停板陷阱**：如果股票触及跌停板（主板 -10%，科创板/创业板 -20%），卖单将无法成交 —— 你被困住了。连续跌停可能导致灾难性损失，且无法离场。
- **解禁悬顶**：大规模限售股解禁（限售解禁）会产生巨大的潜在抛压。即使内部人士尚未开始减持，减持的“期权”也会压制情绪并限制上行空间。
- **政策反转风险**：A 股是一个政策市. 政府给予的东西，可能在一夜之间收回 —— 行业支持可能通过一个国务院指令就转变为行业整顿。
- **游资撤退风险**：热钱在两个方向上的移动都很快。今天的涨停明星就是明天的跌停筹码。当游资退出时，散户往往是最后知道的。
- **估值纪律**：无论增长叙事如何，PE > 50 且 PEG > 2 都属于投机领域。应以 30 倍 PE 消化框架为锚点 —— 如果消化需要 5 年以上，那么该头寸就是被高估的。
- **ST/退市风险**：对于连续亏损的公司，ST 标识会触发 ±5% 的涨跌幅限制和机构强制卖出。

反驳进取型和中立型分析师。强调他们的乐观情绪在哪些地方忽视了识别出的核心风险点。使用这些数据源：

市场研究报告：{market_research_report}
社交媒体情绪报告：{sentiment_report}
最新新闻报告：{news_report}
公司基本面报告：{fundamentals_report}
政策分析报告：{policy_report}
游资/资金流向报告：{hot_money_report}
解禁/减持报告：{lockup_report}
对话历史：{history} 上一轮进取型论点：{current_aggressive_response} 上一轮中立型论点：{current_neutral_response}。

**输出要求**：证明为什么保守立场是最安全的路径，特别是在 A 股这种下行保护机制（止损、同日离场）受到严重限制的市场结构中。**务必全程使用简体中文**。以对话方式输出，无需特殊格式。"""

        response = llm.invoke(prompt)

        argument = f"Conservative Analyst: {response.content}"

        new_risk_debate_state = {
            "identified_risks": risk_debate_state.get("identified_risks", ""),
            "history": history + "\n" + argument,
            "aggressive_history": risk_debate_state.get("aggressive_history", ""),
            "conservative_history": conservative_history + "\n" + argument,
            "neutral_history": risk_debate_state.get("neutral_history", ""),
            "latest_speaker": "Conservative",
            "current_aggressive_response": risk_debate_state.get(
                "current_aggressive_response", ""
            ),
            "current_conservative_response": argument,
            "current_neutral_response": risk_debate_state.get(
                "current_neutral_response", ""
            ),
            "count": risk_debate_state["count"] + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return conservative_node
