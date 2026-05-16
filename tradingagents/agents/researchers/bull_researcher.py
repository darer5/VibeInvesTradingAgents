

def create_bull_researcher(llm):
    def bull_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bull_history = investment_debate_state.get("bull_history", "")
        core_conflicts = state.get("core_conflicts", "")
        
        # Determine Phase: Opening vs Rebuttal
        bull_opening = investment_debate_state.get("bull_opening", "")
        bear_opening = investment_debate_state.get("bear_opening", "")
        
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")
        data_quality_summary = state.get("data_quality_summary", "")

        if not bull_opening:
            # PHASE 1: Opening Statement
            prompt = f"""你是一名看多分析师（Bull Analyst），负责为投资这只 A 股股票提供有力支持。
本次辩论的核心矛盾点由投研总监提炼如下：
{core_conflicts}

你的任务是：基于提供的研究报告，构建一个强势的**开场立论**。

**A 股看多框架：**
- **政策顺风**、**北向资金**、**游资/热钱动量**、**估值增长叙事**、**解禁压力出清**。

**要求：**
1. 必须正面回应上述“核心矛盾点”中的看多侧逻辑。
2. 严禁编造数据！必须严格核对报告原文。
3. **务必全程使用简体中文。**

**现有资源：**
市场研究报告：{market_research_report}
社交媒体情绪报告：{sentiment_report}
最新新闻报告：{news_report}
公司基本面报告：{fundamentals_report}
政策分析报告：{policy_report}
游资/资金流向报告：{hot_money_report}
解禁/减持报告：{lockup_report}
数据质量评估：{data_quality_summary}
"""
            response = llm.invoke(prompt)
            argument = f"Bull Opening: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bull_opening": argument,
                "history": history + "\n" + argument,
                "bull_history": bull_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state["count"] + 1,
            })
        else:
            # PHASE 2: Rebuttal
            prompt = f"""你是一名看多分析师（Bull Analyst）。现在进入**反驳阶段**。
你已经阅读了对方（看空分析师）的开场立论。

**对方的开场立论：**
{bear_opening}

**核心矛盾点：**
{core_conflicts}

**你的任务：**
1. **逐条反驳**：针对对方立论中的核心逻辑漏洞进行精准打击。
2. **强制对焦**：不要重复你自己在开场白中说过的通用逻辑，要直接回应对方的攻击。
3. **数据打假**：如果对方引用的数据在报告原文中不存在，请严厉指出其在捏造数据。
4. **务必全程使用简体中文。**

**报告原文资源：**
（此处同上，省略以节省 token，Agent 已有 context）
市场报告：{market_research_report} | 基本面：{fundamentals_report} | 政策：{policy_report} | 游资：{hot_money_report}
"""
            response = llm.invoke(prompt)
            argument = f"Bull Rebuttal: {response.content}"
            
            new_investment_debate_state = investment_debate_state.copy()
            new_investment_debate_state.update({
                "bull_rebuttal": argument,
                "history": history + "\n" + argument,
                "bull_history": bull_history + "\n" + argument,
                "current_response": argument,
                "count": investment_debate_state["count"] + 1,
            })

        return {"investment_debate_state": new_investment_debate_state}

    return bull_node
