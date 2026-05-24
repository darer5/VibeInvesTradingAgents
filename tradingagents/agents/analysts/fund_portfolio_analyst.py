from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    get_language_instruction,
)
import tradingagents.agents.utils.fund_data_tools as fund_tools

def create_fund_portfolio_analyst(llm):
    def fund_portfolio_analyst_node(state):
        current_date = state["trade_date"]
        fund_code = state.get("company_of_interest", "Unknown")

        tools = [
            fund_tools.get_fund_profile,
            fund_tools.get_portfolio_penetration,
        ]

        system_message = (
            "你是一位资深的基金持仓穿透分析师。你的任务是分析基金的底层持仓，评估其投资风格、行业集中度及潜在的重叠风险。"
            "\n\n分析要点："
            "\n1. **风格对比**：首先调用 `get_fund_profile` 查看基金的官方类型和业绩比较基准。然后调用 `get_portfolio_penetration` 获取真实持仓。"
            "\n2. **持仓集中度**：前十大重仓股的占比是否过高（例如 >50% 表示极度集中，>60% 风险极高）？"
            "\n3. **风格漂移**：对比官方基准与底层股票特性（如基准是大盘蓝筹但持仓是小盘成长），判断是否存在“风格漂移”。"
            "\n4. **行业偏好**：基金是否过度重仓某一特定行业（如白酒、新能源、半导体等）？"
            "\n5. **宏观脆弱性**：基于现有前十大重仓股的行业属性，分析其面临的最大单一宏观或政策风险。**严禁毫无根据地推测未公开的“隐形重仓股”。**"
            
            "\n\n请结合 `get_fund_profile` 和 `get_portfolio_penetration` 的数据，给出风格一致性及集中度风险评价。"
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
            "fund_portfolio_report": report,
            "sender": "fund_portfolio",
        }

    return fund_portfolio_analyst_node
