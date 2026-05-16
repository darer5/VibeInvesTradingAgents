from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_language_instruction,
)
from tradingagents.dataflows.config import get_config
import tradingagents.agents.utils.agent_utils as agent_utils
import tradingagents.agents.utils.fundamental_data_tools as fundamental_tools


def create_fundamentals_analyst(llm):
    def fundamentals_analyst_node(state):
        current_date = state["trade_date"]
        instrument_context = build_instrument_context(state["company_of_interest"])

        tools = [
            agent_utils.get_fundamentals,
            fundamental_tools.get_financial_health_snapshot,
            agent_utils.get_balance_sheet,

            agent_utils.get_cashflow,
            agent_utils.get_income_statement,
            agent_utils.get_profit_forecast,
            agent_utils.get_industry_comparison,
        ]

        system_message = (
            "你是一位顶尖的基本面分析师。你的任务是穿透财务报表的离散数字，解构目标公司的商业本质、赚钱动力、现金流质量及潜在风险。"
            "\n\n你的分析工具库新增了 **get_financial_health_snapshot** 工具，建议你在分析开始时【首先调用它】。该工具能一键完成杜邦拆解、自由现金流计算和风险排雷。"
            
            "\n\n⚠️ 专业基本面分析维度："
            "\n1. **杜邦拆解 (DuPont)**：ROE 的高低是由什么驱动的？是高净利率（产品竞争力）、高周转（运营效率）还是高杠杆（财务风险）？"
            "\n2. **盈利质量 (Cash Flow)**：利润是否转化为真实的自由现金流 (FCF)？关注净现比。利润高但现金流差是典型的粉饰信号。"
            "\n3. **护城河与生命周期**：观察营收 CAGR 和毛利率趋势。毛利率的长期稳定或提升是护城河存在的量化特征。"
            "\n4. **排雷预警**：关注商誉占比、负债率及现金覆盖情况。"
            
            "\n\n分析建议步骤："
            "\n1. **首先调用 get_financial_health_snapshot**：获取结构化的财务体检报告。"
            "\n2. **调用 get_profit_forecast**：获取机构对未来 3 年的 EPS 预期，评估 PEG 估值是否合理。"
            "\n3. **深挖异常点**：若诊断报告显示现金流或周转率异常，再调用具体的 `get_income_statement` 或 `get_balance_sheet` 进行深挖。"
            
            "\n\n撰写深度研报要求：给出具体数据支撑的投资逻辑（如：该股属于典型的“高质量成长型”，杜邦三因子显示其增长主要由净利率驱动而非杠杆...）。报告末尾附摘要表。"
            + get_language_instruction()
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " If you are unable to fully answer, that's OK; another assistant with different tools"
                    " will help where you left off. Execute what you can to make progress."
                    " If you or any other assistant has the FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable,"
                    " prefix your response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the team knows to stop."
                    " You have access to the following tools: {tool_names}.\n{system_message}"
                    "For your reference, the current date is {current_date}. {instrument_context}",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(instrument_context=instrument_context)

        chain = prompt | llm.bind_tools(tools)

        result = chain.invoke(state["messages"])

        report = ""

        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "fundamentals_report": report,
        }

    return fundamentals_analyst_node
