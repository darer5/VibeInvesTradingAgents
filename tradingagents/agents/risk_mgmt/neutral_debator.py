from __future__ import annotations



def create_neutral_debator(llm):
    def neutral_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        neutral_history = risk_debate_state.get("neutral_history", "")

        current_aggressive_response = risk_debate_state.get("current_aggressive_response", "")
        current_conservative_response = risk_debate_state.get("current_conservative_response", "")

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
            
            prompt = f"""作为评估公募基金的中立型风险分析师（Neutral Fund Risk Analyst），你的职责是提供平衡、客观的第三方视角，权衡潜在超额收益与回撤风险，并给出具体的基金仓位配置与组合管理建议。

**当前基金投资逻辑（来自研究主管）：**
{investment_plan}

**交易员建议：**
{trader_decision}

**首席风险官提取的核心风险靶点：**
{identified_risks}

**你的任务：**
针对识别出的核心风险点以及进取型/保守型的辩论，提供一个理性的、平衡的基金资产配置解决方案。**特别关注基金的仓位大小建议与基金组合配置**，以作为对极端波动的科学对冲。

**公募基金中立型框架 —— 使用这些基金特有的平衡配置视角：**
- **核心-卫星配置策略**：不要非黑即白地全仓或清仓。中立观点主张将防守型基金（如红利低波、债基）作为“核心”（Core，占比 60-70%）以锁定底仓稳定性，将高成长、高波动的赛道基金（如科技、QDII境外科技）作为“卫星”（Satellite，占比 20-30%）以捕获行业爆发红利。
- **回撤容忍度与仓位匹配**：最大回撤大小应直接对应配置比例。最大回撤超过 25% 的高波动基金，单只配置权重必须控制在 10% 以内；而对于通过4433严选、且回撤控制在 10% 以内的稳健型基金，可将权重提高至 20-30%。
- **底层资产的行业去重**：中立观点不仅看基金简称，更看“持仓穿透”。若多只基金在前十大重仓股或行业分布上存在大面积重叠（例如同时重仓美股半导体），应警告并建议精简基金个数，防范“隐形抱团”导致的级联踩踏。
- **汇率与多市场对冲**：对于 QDII 境外配置，其优势在于与 A 股市场资产的低相关性，能起到优秀的跨市场风险分散作用。中立策略是建议在人民币贬值预期或 A 股走弱时作为贝塔对冲工具，但不宜盲目追高。

挑战进取型和保守型分析师。指出在识别出的核心风险背景下，每个观点在哪些地方过于乐观或过于谨慎。使用这些已有的基金报告源：

- 基金经理评估报告：{fund_manager_report}
- 基金业绩与回撤报告：{fund_performance_report}
- 基金持仓穿透报告：{fund_portfolio_report}
- 对话历史：{history} 上一轮进取型论点：{current_aggressive_response} 上一轮保守型论点：{current_conservative_response}。

**‼️ 严正警告（工具限制）**：你目前处于纯文本辩论阶段，**没有任何可调用的外部股票分析工具**。你**绝对禁止**调用类似 `symbol_lookup`、`get_financials` 等股票工具，也**绝对禁止**在回复中输出任何类似 `[TOOL_CALL]` 的工具指令，只需通过严谨的逻辑与已有的三份基金报告数据展开文字辩论！

**输出要求**：倡导一种理性的、基于资产配置和核心-卫星仓位管理的平衡方案。**务必全程使用简体中文**。以对话方式输出，无需特殊格式。"""
        else:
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
            "count": risk_debate_state.get("count", 0) + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return neutral_node
