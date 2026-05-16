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

        past_context = state.get("past_context", "")
        lessons_line = (
            f"- Lessons from prior decisions and outcomes:\n{past_context}\n"
            if past_context
            else ""
        )

        prompt = f"""作为投资组合经理（Portfolio Manager），请综合风险分析师的辩论并给出最终的交易决策。

{instrument_context}

---

**A 股交易约束**（必须纳入你的决策考量）：
- T+1 结算：今天买入的股票直到下一个交易日才能卖出。
- 每日涨跌幅限制：主板 ±10%，科创板/创业板 ±20%，ST 股票 ±5%。
- 最小交易单位：主板 100 股（1 手）；科创板/创业板 200 股。
- 交易时间：09:30-11:30，13:00-15:00（北京时间）。
- ST/退市风险：ST 或 *ST 状态发出监管警示；请据此调整仓位大小。
- 融资融券资格：并非所有 A 股都具有两融资格；除非特别说明，否则假设仅限现金交易。

---

**评级标准**（仅选其一）：
- **买入**：有强烈的信心入场或加仓。
- **增持**：前景看好，建议逐渐增加敞口。
- **持有**：维持当前头寸，无需采取行动。
- **减持**：减少敞口，部分获利了结。
- **卖出**：平仓或回避入场。

**上下文信息：**
- 研究主管的投资计划：**{research_plan}**
- 交易员的交易建议：**{trader_plan}**
{lessons_line}
**风险分析师辩论历史：**
{history}

---

请果断决策，并将每一个结论都锚定在分析师提供的具体证据中。请**务必全程使用简体中文**进行回答。{get_language_instruction()}"""

        final_trade_decision = invoke_structured_or_freetext(
            structured_llm,
            llm,
            prompt,
            render_pm_decision,
            "Portfolio Manager",
        )

        new_risk_debate_state = {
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
