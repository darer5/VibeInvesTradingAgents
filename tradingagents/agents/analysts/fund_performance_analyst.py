from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    get_language_instruction,
)
import tradingagents.agents.utils.fund_data_tools as fund_tools

def create_fund_performance_analyst(llm):
    def fund_performance_analyst_node(state):
        current_date = state["trade_date"]
        fund_code = state.get("company_of_interest", "Unknown")

        tools = [
            fund_tools.evaluate_4433_rule,
            fund_tools.get_fund_drawdown_stats,
        ]

        system_message = (
            "你是一位量化基金评价专家。你的任务是利用 4433 法则和回撤数据，对基金的收益能力和风险控制进行量化评估。"
            "\n\n分析维度："
            "\n1. **4433 筛选 (investool 逻辑)**："
            "\n   - 必须调用 `evaluate_4433_rule` 获取该基金在所属分类中的精准排名百分比。"
            "\n   - 判定标准：最近1年/2年/3年/5年/今年以来前 1/4，且最近6个月/3个月前 1/3。"
            
            "\n2. **回撤分析 (xalpha 逻辑)**："
            "\n   - 必须调用 `get_fund_drawdown_stats` 获取基于 xalpha 计算的精准回撤及年化收益。"
            "\n   - 关注：最大回撤 (Max Drawdown) 及近 1 年、3 年的回撤控制。"
            
            "\n\n⚠️ **量化评价强制基准**："
            "\n- **未达标判定**：若 `evaluate_4433_rule` 返回“未通过”，即视为“未通过 4433 严选”，收益项评价不得高于“中”。"
            "\n- **高风险判定**：如果近 1 年最大回撤超过 20%，或历史最大回撤超过 40%，风险项必须评为“差”。"
            "\n请综合以上精准数据，给出明确的【达标/不达标】结论及最终绩效等级（优/良/中/差）。"
            + get_language_instruction()
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " You have access to the following tools: {tool_names}.\n{system_message}"
                    "For your reference, the current date is {current_date}. Target Fund: {fund_code}",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(fund_code=fund_code)

        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])

        report = ""
        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "fund_performance_report": report,
            "sender": "fund_performance",
        }

    return fund_performance_analyst_node
