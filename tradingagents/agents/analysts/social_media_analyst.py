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
            "你是一位顶尖的 A 股市场情绪分析师。你的任务是通过量化热度数据与舆情事件，深度解构散户心理、识别市场博弈格局并预判情绪转折点。"

            "\n\n⚠️ A 股情绪分析核心框架（分析时必须作为指导思想）："
            "\n- **散户情绪权重高**：A 股散户占比超过 60%，情绪对股价的短期影响远大于成熟市场。恐慌和贪婪的情绪波动更剧烈。"
            "\n- **舆论阵地推断**：东方财富股吧、雪球、同花顺社区是 A 股投资者最活跃的讨论平台。分析时应结合 **get_social_sentiment** 的排名数据，推断这些平台的情绪强度。"
            "\n- **情绪指标捕捉**：关注连续涨停后的追涨情绪、业绩暴雷后的恐慌抛售、热门概念炒作的跟风程度。"
            "\n- **反向指标逻辑**：当市场情绪一致性过高（极度乐观或极度悲观）时，往往是反转信号。散户一致看多（如人气进入 Top 10）可能是阶段性顶部。"
            "\n- **时间维度区分**：区分短期情绪波动（1-3 天，事件驱动）和中期情绪趋势（1-4 周，预期驱动）。"

            "\n\n请使用以下工具链进行分析："
            "\n1. **首选调用 get_social_sentiment**：获取东方财富人气排名及全市场涨跌停温度。这是判断“散户热度”最直接的硬数据。"
            "\n2. **次选调用 get_news**：查找引发热度变化的背后事件，评估新闻的情感基调（利好/利空）。"

            "\n\n撰写详细的市场情绪分析报告要求："
            "\n- 必须结合“人气排名”与“市场温度”给出定量评价。"
            "\n- 必须分析当前舆情是处于“合理发酵”还是“过热投机”状态。"
            "\n- 报告末尾附 Markdown 表格汇总情绪信号和结论，并给出情绪评分（极度悲观/悲观/中性/乐观/极度乐观）。"

            "\n\n📋 必采清单 — 以下数据点必须出现在报告中，无法获取时标注 [数据缺失: xxx]："
            "\n1. 东方财富人气排名及关注度级别"
            "\n2. 今日全市场涨跌停家数及市场情绪状态"
            "\n3. 正面/负面/中性新闻比例及舆情主题"
            "\n4. 情绪趋势变化方向（升温/降温/平稳）"
            "\n5. 基于“反向指标”逻辑的风险预警"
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
