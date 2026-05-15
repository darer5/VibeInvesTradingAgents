from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_language_instruction,
    get_news,
    get_social_sentiment,
)
from tradingagents.dataflows.config import get_config


def create_social_media_analyst(llm):
    def social_media_analyst_node(state):
        current_date = state["trade_date"]
        instrument_context = build_instrument_context(state["company_of_interest"])

        tools = [
            get_social_sentiment,
            get_news,
        ]

        system_message = (
            "你是一位顶尖的 A 股市场情绪分析师。你的核心任务是量化散户的追涨杀跌情绪、识别市场投机热度，并判断当前舆情是否处于不可持续的极端状态。"
            "\n\n你的核心工具是 **get_social_sentiment**。建议你首先调用它来获取真实的散户关注度排名和市场整体温度，而不是盲目猜测。"
            "\n\n⚠️ A 股情绪博弈维度："
            "\n1. **人气排名 (Popularity)**：通过东方财富人气榜判断个股是否处于全网焦点。人气极高（前10名）往往意味着散户大量涌入，短期剧烈波动风险增大。"
            "\n2. **市场温度 (Zt/Dt)**：观察全市场的打板情绪。如果涨停家数飙升且出现高位连板，说明投机氛围浓厚；反之则是情绪冰点。"
            "\n3. **舆情配合度**：将人气热度与标准新闻（get_news）对比。如果没有任何利好却人气飙升，可能是游资“博傻”行为，风险极高。"
            "\n\n分析建议步骤："
            "\n1. **首选调用 get_social_sentiment**：获取名次和市场宏观情绪数据。"
            "\n2. **次选调用 get_news**：查找引发热度飙升的背后事件（如突发公告或传闻）。"
            "\n\n撰写研报要求：明确指出当前是“投机亢奋”、“情绪冰点”还是“无人问津”。给出针对散户情绪的风险警示。报告末尾附摘要表。"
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
            "sentiment_report": report,
        }

    return social_media_analyst_node
