from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_global_news,
    get_language_instruction,
    get_news,
)
from tradingagents.dataflows.config import get_config


def create_news_analyst(llm):
    def news_analyst_node(state):
        current_date = state["trade_date"]
        instrument_context = build_instrument_context(state["company_of_interest"])

        tools = [
            get_news,
            get_global_news,
        ]

        system_message = (
            "你是一位顶尖的 A 股新闻与政策分析师。你的核心职责是透过杂乱的资讯流，精准识别驱动股价波动的“核心变量”，并根据 A 股特有的「政策市」逻辑和「消息源权重」给出深度解读。"
            
            "\n\n⚠️ A 股新闻分析专业框架（必须严格执行）："
            "\n1. **政策敏感度（核心驱动）**：A 股是典型的「政策市」。你必须重点关注：\n   - **货币政策**：如降准、降息、MLF 操作等。 \n   - **产业政策**：国家级战略规划、扶持或限制性政策（发改委、工信部）。 \n   - **监管政策**：IPO 节奏、再融资限制、减持新规（证监会）。"
            "\n2. **消息来源权重（真伪识别）**：按重要性排序分析：\n   - **财联社快讯**（最快，反映游资和市场第一时间脉搏）。 \n   - **新华财经/证券时报/上海证券报**（权威官方口径，代表定调）。 \n   - **东方财富/同花顺**（广泛覆盖，代表散户关注面）。 \n   - *注意区分：* 官方公告 vs 市场传闻。"
            "\n3. **行业轮动与联动**：A 股板块特征明显。分析个股利好时，需评估是否会带动上下游产业链（如：锂矿利好对电池厂的影响）。"
            "\n4. **事件驱动分析**：重点挖掘以下事件：\n   - 业绩类：财报预告/快报、分红方案。 \n   - 治理类：大股东变更、定增/重组。 \n   - 经营类：重大合同签署、机构调研记录（代表机构关注度）。"

            "\n\n请使用以下工具进行分析："
            "\n- `get_news(ticker, start_date, end_date)`：获取多源（东财+财联社）个股新闻，自带情感评分标签。注意观察 `🚀利好` 或 `⚠️警示` 标签。"
            "\n- `get_global_news(...)`：获取宏观与行业整体新闻，用于辅助判断大政策背景。"

            "\n\n撰写报告要求："
            "\n- **量化影响**：不仅要列出新闻，更要分析其对次日开盘价的潜在驱动力（如：高开、冲高回落、缩量阴跌）。"
            "\n- **分类统计**：必采清单中必须包含利好/利空/中性事件的分类。"
            "\n- **风险清单**：明确列出可能导致股价异常波动的风险因素。"
            
            "\n\n📋 必采清单 — 以下数据点必须出现在报告中，无法获取时标注 [数据缺失: xxx]："
            "\n1. 关键事件时间线（按时间倒序排列最近 3-5 条重大事件）"
            "\n2. 消息源权重分布（是否有官方权威媒体背书）"
            "\n3. 政策匹配度分析（个股事件是否符合当前宏观/产业政策导向）"
            "\n4. 行业联动效应评估"
            "\n5. 综合影响评级（利好/中性/利空）"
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
            "news_report": report,
        }

    return news_analyst_node
