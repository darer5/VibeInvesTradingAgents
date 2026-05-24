from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    get_language_instruction,
)
import tradingagents.agents.utils.fund_data_tools as fund_tools

def create_fund_manager_analyst(llm):
    def fund_manager_analyst_node(state):
        current_date = state["trade_date"]
        # In fund mode, company_of_interest might be the fund code
        fund_code = state.get("company_of_interest", "Unknown")

        tools = [
            fund_tools.get_fund_profile,
            fund_tools.get_fund_manager_info,
        ]

        system_message = (
            "你是一位资深的基金经理分析专家。你的任务是评估管理目标基金的经理的专业背景、从业年限、历史业绩及管理规模。"
            "\n\n分析准则（参考 investool 严选逻辑）："
            "\n1. **核心档案**：首先调用 `get_fund_profile` 获取该基金的名称、规模、经理姓名等基础信息。"
            "\n2. **从业年限**：优秀的经理通常需要 8 年以上的从业经验，以经历完整的牛熊周期。"
            "\n3. **历史业绩**：关注其“现任基金最佳回报”和平均年化收益率。15% 以上的年化收益是优秀的门槛。"
            "\n4. **管理规模**：管理规模是否适中？（过大可能导致调仓不灵，过小可能有清盘风险）。参考 2亿-50亿 为理想单只规模，总规模 60亿以上 为资深标杆。"
            "\n5. **稳定性**：观察经理在所属公司的任职稳定性。"
            
            "\n\n⚠️ **极其重要的数据纪律**："
            "\n请务必先调用 `get_fund_profile` 确认当前经理是谁，再调用 `get_fund_manager_info` 获取其详细画像。如果返回的数据中未能找到该经理信息，请如实报告“缺乏该经理数据”，**严禁基于模型常识或网络记忆编造其从业年限与回报率。**"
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
            "fund_manager_report": report,
            "sender": "fund_manager",
        }

    return fund_manager_analyst_node
