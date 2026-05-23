from __future__ import annotations

from tradingagents.agents.utils.agent_utils import build_instrument_context

def create_risk_extractor(llm):
    def risk_extractor_node(state) -> dict:
        instrument_context = build_instrument_context(state["company_of_interest"])
        analysis_type = state.get("analysis_type", "stock")
        
        investment_plan = state["investment_plan"]
        trader_plan = state["trader_investment_plan"]
        
        if analysis_type == "fund":
            # 基金模式数据源
            fund_manager_report = state.get("fund_manager_report", "")
            fund_performance_report = state.get("fund_performance_report", "")
            fund_portfolio_report = state.get("fund_portfolio_report", "")
            
            prompt = f"""作为评估公募基金的首席风险官（Chief Risk Officer），你的任务是分析当前的基金投资建议并识别出最致命的 3-5 个基金特有风险点。

{instrument_context}

**当前基金投资决策逻辑：**
{investment_plan}

**交易员交易实施细节：**
{trader_plan}

请结合以下基金专业分析报告，提炼出针对该决策的 3-5 个核心风险靶点：
- 基金经理评估报告：{fund_manager_report}
- 基金业绩与回撤报告：{fund_performance_report}
- 基金持仓穿透与行业分布报告：{fund_portfolio_report}

**输出要求：**
- 针对基金的“基金经理稳定性”、“历史业绩稳定性/回撤风险”、“持仓集中度/风格漂移/行业暴露”等基金核心风险进行提炼。
- 提炼 3-5 个具体、清晰、有针对性的风险点。
- 每个风险点用一句话概括。
- 务必全程使用简体中文。
- 仅输出风险点列表，无需其他开场白，更绝对禁止生成任何类似股票工具调用的代码！"""
        else:
            # 股票模式数据源
            market_report = state["market_report"]
            sentiment_report = state["sentiment_report"]
            news_report = state["news_report"]
            fundamentals_report = state["fundamentals_report"]
            policy_report = state.get("policy_report", "")
            hot_money_report = state.get("hot_money_report", "")
            lockup_report = state.get("lockup_report", "")

            prompt = f"""作为首席风险官（Chief Risk Officer），你的任务是分析当前的投资计划并识别出最致命 of 3-5 个风险点。

{instrument_context}

**当前投资逻辑：**
{investment_plan}

**交易员建议：**
{trader_plan}

请结合以下数据源，提炼出针对该决策的 3-5 个核心风险靶点：
- 市场研究报告：{market_report}
- 社交媒体情绪报告：{sentiment_report}
- 最新新闻报告：{news_report}
- 公司基本面报告：{fundamentals_report}
- 政策分析报告：{policy_report}
- 游资/资金流向报告：{hot_money_report}
- 解禁/减持报告：{lockup_report}

**输出要求：**
- 提炼 3-5 个具体、清晰、有针对性的风险点。
- 每个风险点用一句话概括。
- 务必全程使用简体中文。
- 仅输出风险点列表，无需其他开场白。"""

        response = llm.invoke(prompt)
        identified_risks = response.content

        # Initialize risk_debate_state if not exists (though setup.py should handle it)
        risk_debate_state = state.get("risk_debate_state", {
            "aggressive_history": "",
            "conservative_history": "",
            "neutral_history": "",
            "history": "",
            "latest_speaker": "Extractor",
            "current_aggressive_response": "",
            "current_conservative_response": "",
            "current_neutral_response": "",
            "judge_decision": "",
            "count": 0
        })
        
        risk_debate_state["identified_risks"] = identified_risks
        risk_debate_state["latest_speaker"] = "Extractor"

        return {"risk_debate_state": risk_debate_state}

    return risk_extractor_node
