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
        ticker = state["company_of_interest"]
        analysis_type = state.get("analysis_type", "stock")
        
        if analysis_type == "fund":
            instrument_context = f"**当前研究标的（基金）**：{ticker}\n**分析模式**：公募基金深度投研"
        else:
            instrument_context = build_instrument_context(ticker)

        history = state["investment_debate_state"].get("history", "")

        investment_debate_state = state["investment_debate_state"]

        debate = state["investment_debate_state"]
        core_conflicts = state.get("core_conflicts", "")
        
        # Build structured history for the prompt
        structured_history = f"""**本次辩论核心冲突点：**
{core_conflicts}

---

**第一阶段：开场立论**
- 看多方立论：{debate.get('bull_opening', '无')}
- 看空方立论：{debate.get('bear_opening', '无')}

**第二阶段：互相反驳**
- 看多方反驳：{debate.get('bull_rebuttal', '无')}
- 看空方反驳：{debate.get('bear_rebuttal', '无')}
"""

        prompt = f"""作为研究主管（Research Manager），你的职责是审阅这一场结构化辩论，并给出最终投资计划。

{instrument_context}

**特别裁判准则：**
1. **消除近因偏差**：辩论采用“背靠背反驳”机制。请平等审查双方的立论和反驳，不要因为某一方是最后一个发言就产生偏见。
2. **聚焦冲突**：重点看双方是如何应对“核心冲突点”的。哪一方的数据更真实（无编造）、逻辑更严密？
3. **数据纪律**：如果某一方被指出编造数据且无法自圆其说，其观点权重应大幅下调。

---

**评级标准**（仅选其一）：
- **买入**：对看多逻辑有强烈的信心；建议建仓或加仓。
- **增持**：持建设性观点；建议逐渐增加敞口。
- **持有**：中立观点；建议维持当前头寸。
- **减持**：谨慎观点；建议削减敞口。
- **卖出**：对看空逻辑有强烈的信心；建议平仓或回避该头寸。

只要辩论中最有力的论点支持某个方向，就请坚定表态；仅在双方证据确实完全均衡的情况下才保留“持有”。

---

**辩论完整记录：**
{structured_history}"""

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
            "count": investment_debate_state.get("count", 0),
        }

        return {
            "investment_debate_state": new_investment_debate_state,
            "investment_plan": investment_plan,
        }

    return research_manager_node
