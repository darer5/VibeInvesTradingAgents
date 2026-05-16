"""Research Manager: turns the bull/bear debate into a structured investment plan for the trader."""

from __future__ import annotations

from tradingagents.agents.schemas import ResearchPlan, render_research_plan
from tradingagents.agents.utils.agent_utils import build_instrument_context
from tradingagents.agents.utils.structured import (
    bind_structured,
    invoke_structured_or_freetext,
)


def create_research_manager(llm):
    structured_llm = bind_structured(llm, ResearchPlan, "Research Manager")

    def research_manager_node(state) -> dict:
        instrument_context = build_instrument_context(state["company_of_interest"])
        history = state["investment_debate_state"].get("history", "")

        investment_debate_state = state["investment_debate_state"]

        prompt = f"""作为研究主管（Research Manager）和辩论主持人，你的职责是批判性地评估本轮辩论，并为交易员提供一份清晰、可操作的投资计划。

{instrument_context}

注意：这是一只 A 股（中国大陆）股票。在综合辩论观点时，请务必考虑监管政策影响、游资/资金流向动态以及解禁/内部减持风险。

---

**评级标准**（仅选其一）：
- **买入**：对看多逻辑有强烈的信心；建议建仓或加仓。
- **增持**：持建设性观点；建议逐渐增加敞口。
- **持有**：中立观点；建议维持当前头寸。
- **减持**：谨慎观点；建议削减敞口。
- **卖出**：对看空逻辑有强烈的信心；建议平仓或回避该头寸。

只要辩论中最有力的论点支持某个方向，就请坚定表态；仅在双方证据确实完全均衡的情况下才保留“持有”。

---

**辩论历史：**
{history}"""

        investment_plan = invoke_structured_or_freetext(
            structured_llm,
            llm,
            prompt,
            render_research_plan,
            "Research Manager",
        )

        new_investment_debate_state = {
            "judge_decision": investment_plan,
            "history": investment_debate_state.get("history", ""),
            "bear_history": investment_debate_state.get("bear_history", ""),
            "bull_history": investment_debate_state.get("bull_history", ""),
            "current_response": investment_plan,
            "count": investment_debate_state["count"],
        }

        return {
            "investment_debate_state": new_investment_debate_state,
            "investment_plan": investment_plan,
        }

    return research_manager_node
