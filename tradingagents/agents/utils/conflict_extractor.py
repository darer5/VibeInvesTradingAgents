"""Conflict Extractor: Identifies the core logical contradictions across analyst reports to focus the debate."""

from __future__ import annotations


def create_conflict_extractor(llm):
    def conflict_extractor_node(state) -> dict:
        market_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")
        ticker = state["company_of_interest"]

        prompt = f"""你是一名资深投研总监，正在主持一场关于股票 {ticker} 的多空辩论。
在辩论开始前，你需要审阅以下 7 份分析师报告，并提炼出 2-4 个最核心的“逻辑矛盾点”或“多空对峙焦点”。

**分析师报告：**
- 市场分析报告：{market_report}
- 情绪分析报告：{sentiment_report}
- 新闻分析报告：{news_report}
- 基本面分析报告：{fundamentals_report}
- 政策分析报告：{policy_report}
- 游资/资金流向报告：{hot_money_report}
- 解禁/减持报告：{lockup_report}

**任务要求：**
1. 找出看多逻辑和看空逻辑之间碰撞最激烈的地方。
2. 矛盾点应具体且深刻（例如：高成长的预期 vs 已经透支的估值；政策的强力支持 vs 游资的高位获利离场）。
3. 请以列表形式输出 2-4 个矛盾点。
4. 语言简洁有力。
5. **必须全程使用简体中文。**

**输出格式示例：**
1. **[矛盾焦点：估值 vs 情绪]**：基本面报告指出当前 PE 处于历史 90% 分位，而情绪报告显示散户热度正处于爆发期，辩论应探讨情绪能否继续支撑高溢价。
2. **[矛盾焦点：政策红利 vs 供给冲击]**：政策报告强调了行业长期利好，但解禁报告提示下周有大规模高管减持，辩论应探讨政策利好能否对冲流动性压力。
"""

        response = llm.invoke(prompt)
        core_conflicts = response.content

        return {"core_conflicts": core_conflicts}

    return conflict_extractor_node
