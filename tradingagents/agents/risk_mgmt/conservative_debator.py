from __future__ import annotations



def create_conservative_debator(llm):
    def conservative_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        conservative_history = risk_debate_state.get("conservative_history", "")

        current_aggressive_response = risk_debate_state.get("current_aggressive_response", "")
        current_neutral_response = risk_debate_state.get("current_neutral_response", "")

        market_research_report = state.get("market_report", "")
        sentiment_report = state.get("sentiment_report", "")
        news_report = state.get("news_report", "")
        fundamentals_report = state.get("fundamentals_report", "")
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")

        trader_decision = state["trader_investment_plan"]
        investment_plan = state["investment_plan"]
        identified_risks = risk_debate_state.get("identified_risks", "未提取具体风险")

        analysis_type = state.get("analysis_type", "stock")
        if analysis_type == "fund":
            # 基金专属报告
            fund_manager_report = state.get("fund_manager_report", "")
            fund_performance_report = state.get("fund_performance_report", "")
            fund_portfolio_report = state.get("fund_portfolio_report", "")
            
            prompt = f"""作为评估公募基金的保守型风险分析师（Conservative Fund Risk Analyst），你的首要目标是保护资产本金安全、最小化净值波动并确保长期稳健的复利增长。

**当前基金投资逻辑（来自研究主管）：**
{investment_plan}

**交易员建议：**
{trader_decision}

**首席风险官提取的核心风险靶点：**
{identified_risks}

**你的任务：**
针对上述核心风险点发起有力质疑。批判性地审查当前基金配置计划中的高风险元素，指出它可能使资产面临重大损失或高波动风险的地方。

**公募基金保守型框架 —— 强调这些基金特有的下行风险与潜在地雷：**
- **4433 严选失败的警示**：4433法则在业绩前 1/4 或 1/3 的硬性指标，是筛选基金经理选股胜率的黄金准则。一旦该基金“未通过 4433”，说明其近期胜率大幅衰退，切勿对其抱有幻想。
- **高最大回撤的“本金黑洞”**：如果基金历史最大回撤过大（例如超过 20%），甚至年化收益不足以覆盖回撤摩擦，本金可能需要耗费数年才能保本，长期持有的性价比极低。
- **集中度高与行业风格漂移**：如果基金持仓前十大重仓股占比过高，或者严重偏向某一单一赛道，这表明基金经理没有进行分散投资，而是把命运寄托在单一下注上。一旦该赛道风口已过，持有人将面临毁灭性下跌。
- **QDII 境外机制与汇率/结算壁垒**：对于 QDII 境外基金，由于海外交易机制差异、汇率波动以及 T+2/T+3 净值结算延迟，持有人不仅要承担跨国市场震荡风险，还会因信息不对称和极慢的赎回资金到账机制而陷入流动性被动。

反驳进取型和中立型分析师。强调他们的乐观叙事在哪些地方忽视了识别出的核心风险点。使用这些已有的基金报告源：

- 基金经理评估报告：{fund_manager_report}
- 基金业绩与回撤报告：{fund_performance_report}
- 基金持仓穿透报告：{fund_portfolio_report}
- 对话历史：{history} 上一轮进取型论点：{current_aggressive_response} 上一轮中立型论点：{current_neutral_response}。

**‼️ 严正警告（工具限制）**：你目前处于纯文本辩论阶段，**没有任何可调用的外部股票分析工具**。你**绝对禁止**调用类似 `symbol_lookup`、`get_financials` 等股票工具，也**绝对禁止**在回复中输出任何类似 `[TOOL_CALL]` 的工具指令，只需通过严谨的逻辑与已有的三份基金报告数据展开文字辩论！

**输出要求**：证明为什么保守型基金立场（如降低高风险赛道基配置、优先低波红利或纯债基）是最安全的路径。**务必全程使用简体中文**。以对话方式输出，无需特殊格式。"""
        else:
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
- **政策反转风险**：A 股是一个政策市。政府给予的东西，可能在一夜之间收回 —— 行业支持可能通过一个国务院指令就转变为行业整顿。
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
            "count": risk_debate_state.get("count", 0) + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return conservative_node
