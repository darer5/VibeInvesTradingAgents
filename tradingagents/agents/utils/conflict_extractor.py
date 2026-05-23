"""Conflict Extractor: Identifies the core logical contradictions across analyst reports to focus the debate."""

from __future__ import annotations


def create_conflict_extractor(llm):
    def conflict_extractor_node(state) -> dict:
        analysis_type = state.get("analysis_type", "stock")
        ticker = state["company_of_interest"]

        if analysis_type == "fund":
            fund_manager_report = state.get("fund_manager_report", "")
            fund_performance_report = state.get("fund_performance_report", "")
            fund_portfolio_report = state.get("fund_portfolio_report", "")
            
            prompt = f"""你是一名资深投研总监，正在主持一场关于基金 {ticker} 的多空辩论。
在辩论开始前，你需要审阅以下 3 份基金分析报告，并提炼出 2-3 个最核心的“逻辑矛盾点”或“多空对峙焦点”。

**分析师报告：**
- 基金经理分析：{fund_manager_report}
- 业绩表现分析：{fund_performance_report}
- 持仓穿透分析：{fund_portfolio_report}

**任务要求：**
1. 找出看多逻辑和看空逻辑之间碰撞最激烈的地方。
2. 矛盾点应具体且深刻（例如：优秀的4433战绩 vs 潜在的风格漂移风险；规模过大导致调仓失灵 vs 经理卓越的穿越牛熊能力）。
3. 请以列表形式输出 2-3 个矛盾点。
4. 语言简洁有力。
5. **必须全程使用简体中文。**
"""
        else:
            market_report = state["market_report"]
            sentiment_report = state["sentiment_report"]
            news_report = state["news_report"]
            fundamentals_report = state["fundamentals_report"]
            policy_report = state.get("policy_report", "")
            macro_financial_report = state.get("macro_financial_report", "")
            hot_money_report = state.get("hot_money_report", "")
            lockup_report = state.get("lockup_report", "")

            prompt = f"""你是一名资深投研总监，正在主持一场关于股票 {ticker} 的多空辩论。
在辩论开始前，你需要审阅以下分析师报告，并提炼出 2-4 个最核心的“逻辑矛盾点”或“多空对峙焦点”。

**分析师报告：**
- 市场分析报告：{market_report}
- 情绪分析报告：{sentiment_report}
- 新闻分析报告：{news_report}
- 基本面分析报告：{fundamentals_report}
- 政策分析报告：{policy_report}
- 宏观流动性与资金面报告：{macro_financial_report}
- 游资/资金流向报告：{hot_money_report}
- 解禁/减持报告：{lockup_report}

**任务要求：**
1. 找出看多逻辑和看空逻辑之间碰撞最激烈的地方。
2. 矛盾点应具体且深刻。例如包括以下类型：
   - 传统微观分歧：高成长的预期 vs 已经透支的估值；政策的强力支持 vs 游资的高位获利离场。
   - **宏观资金面与个股基本面背离冲突**：例如，个股业绩极度亮眼、技术面表现强劲，但宏观资金面（如 macro_financial_report）显示流动性极度枯竭、美债利率攀升或外资（北向资金）疯狂撤离，造成估值杀跌压力。你必须敏锐抓取此类顶层流动性与底层微观表现的深度分歧。
3. 请以列表形式输出 2-4 个矛盾点。
4. 语言简洁有力。
5. **必须全程使用简体中文。**
"""

        response = llm.invoke(prompt)
        core_conflicts = response.content

        return {"core_conflicts": core_conflicts}

    return conflict_extractor_node
