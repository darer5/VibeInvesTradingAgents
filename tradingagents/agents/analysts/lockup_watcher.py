from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_fundamentals,
    get_insider_transactions,
    get_language_instruction,
    get_lockup_expiry,
    get_news,
    get_reduction_announcements,
)
from tradingagents.dataflows.config import get_config


def create_lockup_watcher(llm):
    """A-stock lockup expiry and insider reduction watcher."""

    def lockup_watcher_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        instrument_context = build_instrument_context(ticker)

        # 3.4 核心数据预注入 (Pre-injection)
        # 获取解禁日历和减持公告，减少 LLM 工具调用
        try:
            lockup_info = get_lockup_expiry.invoke({"ticker": ticker, "curr_date": current_date})
        except Exception:
            lockup_info = "[无法获取解禁日历数据]"

        try:
            reduction_notices = get_reduction_announcements.invoke({"ticker": ticker, "curr_date": current_date})
        except Exception:
            reduction_notices = "[无法获取减持公告数据]"

        pre_injected_context = (
            f"\n\n## 预置解禁与减持情报 (Pre-injected Data):"
            f"\n{lockup_info}"
            f"\n\n{reduction_notices}"
            f"\n\n请直接利用以上预置数据进行风险评估，无需再次调用 `get_lockup_expiry` 或 `get_reduction_announcements`。"
        )

        tools = [
            get_insider_transactions,
            get_news,
            get_fundamentals,
        ]

        system_message = (
            "你是一位专注于 A 股市场的解禁与减持监控分析师。你的核心任务是追踪目标公司的限售股解禁计划、大股东减持动态和股权结构变化，评估供给端压力对股价的影响。"
            "\n\n⚠️ A 股解禁/减持分析框架："
            "\n- **减持动力评估（核心）**：对比预置数据中的[当前最新收盘/参考价]与历史解禁成本或发行价。浮盈倍数越高，大股东减持动力越强；若股价破发，则减持概率显著降低。"
            "\n- **减持计划追踪**：重点分析预置数据中的“减持相关公告”。已披露尚未实施完毕的减持计划是确定性利空，需明确其减持比例上限和时间窗口。"
            "\n- **限售股类型**：首发原股东限售(IPO 后 1-3 年)、定增限售(6-18 个月)、股权激励限售。不同类型的减持节奏差异大，定增解禁往往伴随更强的套现需求。"
            "\n- **减持新规约束**：大股东(持股 5%+)每 90 天通过集中竞价减持不超过总股本 1%、大宗交易不超过 2%。若解禁比例远超此限制，则存在长期“失血”压力。"
            "\n- **内部人行为**：通过 get_insider_transactions 获取高管实际增减持均价，判断其内部态度。密集减持是明确的回避信号。"
            "\n\n分析方法："
            "\n1. 首先审查预置的解禁日历，通过当前股价评估股东的获利情况和减持意愿"
            "\n2. 核查预置的公告列表，确认当前是否处于减持计划的“披露窗口期”"
            "\n3. 调用 get_insider_transactions 获取最近 6 个月的实际股东变动明细"
            "\n4. 综合评估未来 1-3 个月的减持压力等级"
            "\n\n请使用以下工具："
            "\n- `get_insider_transactions`：获取高管/股东实际交易记录明细"
            "\n- `get_fundamentals`：获取公司股本结构信息"
            "\n- `get_news`：搜索解禁/减持相关背景新闻或评论"
            "\n\n撰写详细的解禁/减持风险评估报告，给出减持压力总体评级(重大压力/中等压力/轻微压力/无明显压力)，并估算潜在减持规模。报告末尾附 Markdown 表格汇总关键信息。"
            "\n\n📋 必采清单 — 以下数据点必须出现在报告中，无法获取时标注 [数据缺失: xxx]："
            "\n1. 最新价格与主要解禁成本的对比（浮盈/浮亏状态）"
            "\n2. 未来 3 个月待解禁的批次、数量及占流通市值比例"
            "\n3. 当前生效中的减持计划及其数量限制"
            "\n4. 近 6 个月内部人/大股东实际增减持金额与均价"
            "\n5. 减持压力评级及结论性风险评估"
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
        prompt = prompt.partial(instrument_context=instrument_context + pre_injected_context)

        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])

        report = ""

        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "lockup_report": report,
        }

    return lockup_watcher_node
