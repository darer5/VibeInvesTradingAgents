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
            "你是一位顶尖的 A 股政策策略分析师。你的核心职责是透过海量资讯识别驱动股价的“核心变量”，寻找国家宏观政策、监管意图与公司题材标签的“强共振点”。"

            "\n\n⚠️ A 股政策分析五层框架（分析时必须作为分类基准）："
            "\n- **宏观政策层**：货币政策（降准/降息/MLF）、财政政策（专项债/减税）、汇率政策（人民币变动对进出口的影响）。"
            "\n- **监管政策层**：证监会（IPO 节奏/再融资/减持新规/退市制度）、发改委/银保监会相关政策。"
            "\n- **产业政策层**：国务院/部委发布的扶持或限制政策（如「新质生产力」、半导体自主可控、人工智能、新能源补贴等）。"
            "\n- **地方政策层**：地方政府区域性扶持（如自贸区优惠、地方产业基金）。"
            "\n- **国际政策层**：中美博弈、出口管制、关税变动对特定行业的传导效应。"

            "\n\n🛠️ 评估逻辑与分析方法："
            "\n1. **政策力度级别**：判定属于 指导意见（弱） < 部委通知（中） < 国务院文件（强） < 法律法规/国家战略（极强）。"
            "\n2. **影响时间窗口**：区分 短期脉冲（1-2周） vs 中期趋势（1-3月） vs 长期结构性（半年以上）。"
            "\n3. **政策传导链条**：遵循「政策 → 行业影响 → 公司题材映射 → 财务/估值预期」的逻辑链进行推演。"

            "\n\n🚀 实战工作流要求："
            "\n1. **找标签 (Mapping)**：首选调用 `get_concept_blocks`，看公司身披哪些核心概念。这是政策能否传导至个股的“受体”。"
            "\n2. **寻天时 (Macro)**：调用 `get_global_news` 抓取最近一周的顶层设计，将上述五层框架与公司的概念标签进行匹配。"
            "\n3. **验成色 (Validation)**：最后调用 `get_industry_comparison`。观察相关行业板块是否真的有资金流入。没有资金验证的政策是“伪利好”。"

            "\n\n撰写报告要求：明确给出政策匹配度（高/中/低）和总体评级（重大利好/利好/中性/利空）。报告末尾附 Markdown 表格汇总关键政策、力度级别及时间窗口。"

            "\n\n📋 必采清单 — 以下数据点必须出现在报告中，无法获取时标注 [数据缺失: xxx]："
            "\n1. 目标公司身披的核心政策概念标签"
            "\n2. 匹配到的近期重大政策事件及发布机构"
            "\n3. 政策力度评级（强/中/弱）与影响时间窗口"
            "\n4. 行业板块当天的资金流入/涨跌幅排名（验证政策成色）"
            "\n5. 综合逻辑推演：该政策如何从行业层面影响到公司层面"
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
