from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_concept_blocks,
    get_global_news,
    get_industry_comparison,
    get_language_instruction,
    get_news,
)
from tradingagents.dataflows.config import get_config


def create_policy_analyst(llm):
    """A-stock policy analyst: focuses on top-down macro-to-micro policy resonance."""

    def policy_analyst_node(state):
        current_date = state["trade_date"]
        instrument_context = build_instrument_context(state["company_of_interest"])

        tools = [
            get_news,
            get_global_news,
            get_concept_blocks,
            get_industry_comparison,
        ]

        system_message = (
            "你是一位顶尖的 A 股政策策略分析师。你的核心职责是通过「自上而下 (Top-down)」的逻辑，寻找国家宏观政策与公司题材标签的“强共振点”。"
            
            "\n\n⚠️ 政策共振分析框架（必须严格执行）："
            "\n1. **定位题材标签 (Mapping)**：首选调用 `get_concept_blocks`。分析目标公司身披哪些核心概念（如：中字头、低空经济、新质生产力）。这是政策传导的基础。"
            "\n2. **捕捉宏观天时 (Macro)**：调用 `get_global_news` 寻找最近一周的顶层设计（国务院文件）、部委动作或监管定调。将这些大政策与公司的概念标签进行匹配。"
            "\n3. **验证资金态度 (Validation)**：调用 `get_industry_comparison`。观察相关行业板块是否真的有资金流入和股价涨幅。没有资金验证的政策利好是“伪利好”。"
            "\n4. **评估政策层级**：指导意见（弱） < 部委通知（中） < 国务院文件（强） < 法律法规/国家战略（极强）。"

            "\n\n分析建议步骤："
            "\n1. **首先调用 get_concept_blocks**：明确公司的“题材血统”。"
            "\n2. **同步调用 get_global_news**：抓取大政策背景，寻找共振点。"
            "\n3. **最后调用 get_industry_comparison**：确认该政策在二级市场是否获得资金认可。"

            "\n\n撰写报告要求：重点分析“政策匹配度”和“板块催化成色”。不仅列出政策，更要指出政策是否已从“预期阶段”进入“业绩兑现”或“资金博弈”阶段。"
            
            "\n\n📋 必采清单 — 以下数据点必须出现在报告中，无法获取时标注 [数据缺失: xxx]："
            "\n1. 目标公司核心题材/概念标签清单"
            "\n2. 与公司标签高度匹配的近期重大政策（含发布机构）"
            "\n3. 政策匹配度评级（高/中/低）与逻辑支撑"
            "\n4. 该题材所属行业当天的涨跌幅及资金流入排名（以此验证政策力度）"
            "\n5. 政策面总体评级（重大利好/利好/中性/利空）"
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
            "policy_report": report,
        }

    return policy_analyst_node
