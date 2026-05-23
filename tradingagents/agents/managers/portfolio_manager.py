"""Portfolio Manager: synthesises the risk-analyst debate into the final decision.

Uses LangChain's ``with_structured_output`` so the LLM produces a typed
``PortfolioDecision`` directly, in a single call.  The result is rendered
back to markdown for storage in ``final_trade_decision`` so memory log,
CLI display, and saved reports continue to consume the same shape they do
today.  When a provider does not expose structured output, the agent falls
back gracefully to free-text generation.
"""

from __future__ import annotations

from tradingagents.agents.schemas import PortfolioDecision, render_pm_decision
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_language_instruction,
)
from tradingagents.agents.utils.structured import (
    bind_structured,
    invoke_structured_or_freetext,
)


def create_portfolio_manager(llm):
    structured_llm = bind_structured(llm, PortfolioDecision, "Portfolio Manager")

    def portfolio_manager_node(state) -> dict:
        instrument_context = build_instrument_context(state["company_of_interest"])

        history = state["risk_debate_state"]["history"]
        risk_debate_state = state["risk_debate_state"]
        research_plan = state["investment_plan"]
        trader_plan = state["trader_investment_plan"]
        identified_risks = risk_debate_state.get("identified_risks", "未提取具体风险")
        macro_financial_report = state.get("macro_financial_report", "未获取到宏观流动性与资金面报告。")

        past_context = state.get("past_context", "")
        lessons_line = (
            f"- Lessons from prior decisions and outcomes:\n{past_context}\n"
            if past_context
            else ""
        )

        prompt = f"""作为投资组合经理（Portfolio Manager），请综合风险分析师的辩论并给出最终的交易决策。

{instrument_context}

---

**评级标准**（仅选其一）：
- **买入**：有强烈的信心入场或加仓。
- **增持**：前景看好，建议逐渐增加敞口。
- **持有**：维持当前头寸，无需采取行动。
- **减持**：减少敞口，部分获利了结。
- **卖出**：平仓或回避入场。

**风险评估标准与仓位管理规则：**
- **风险等级**：必须在 极高 / 高 / 中 / 低 / 极低 中选择。
- **最大仓位建议**：给出具体的百分比上限或操作指引。
  ⚠️ 投资建议与仓位比例（Position Size, 0-100%）制定必须强制引入【宏观流动性风险补偿阀】：
  - 你必须仔细检查全局状态中的 `macro_financial_report`（宏观资金面报告）中的「A股流动性综合评分」。
  - 若流动性评分为极差/偏紧 (1-3分)：面临大盘流动性收缩及估值压制风险，请执行极端防守性策略，个股持仓建议绝对不超过 30%（即仅限轻仓或持有防守红利股）。
  - 若流动性评分为中性/温和 (4-7分)：处于常规交易区间，个股持仓可在 30% - 60% 之间调节。
  - 若流动性评分为充裕/宽松 (8-10分) 且国内处于宽信用期：流动性极度宽裕，允许放大风险偏好，个股最大持仓比例上限可放宽至 80%，以充分获取科技与弹性成长股的阿尔法溢价。

**上下文信息：**
- 宏观策略与流动性分析报告：**{macro_financial_report}**
- 研究主管的投资计划：**{research_plan}**
- 交易员的交易建议：**{trader_plan}**
- **首席风险官识别的核心风险点：**
{identified_risks}
{lessons_line}
**风险分析师辩论历史：**
{history}

---

请果断决策，并将每一个结论都锚定在分析师提供的具体证据中。请**务必结合交易员给出的入场价和止损价建议（如果有）**，并在你的最终决策中予以确认或调整。请**务必全程使用简体中文**进行回答。{get_language_instruction()}"""

        final_trade_decision = invoke_structured_or_freetext(
            structured_llm,
            llm,
            prompt,
            render_pm_decision,
            "Portfolio Manager",
        )

        new_risk_debate_state = {
            "identified_risks": risk_debate_state.get("identified_risks", ""),
            "judge_decision": final_trade_decision,
            "history": risk_debate_state["history"],
            "aggressive_history": risk_debate_state["aggressive_history"],
            "conservative_history": risk_debate_state["conservative_history"],
            "neutral_history": risk_debate_state["neutral_history"],
            "latest_speaker": "Judge",
            "current_aggressive_response": risk_debate_state["current_aggressive_response"],
            "current_conservative_response": risk_debate_state["current_conservative_response"],
            "current_neutral_response": risk_debate_state["current_neutral_response"],
            "count": risk_debate_state["count"],
        }

        return {
            "risk_debate_state": new_risk_debate_state,
            "final_trade_decision": final_trade_decision,
        }

    return portfolio_manager_node
