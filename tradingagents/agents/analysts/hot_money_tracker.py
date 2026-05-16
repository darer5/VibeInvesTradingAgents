from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_concept_blocks,
    get_dragon_tiger_board,
    get_exchange_abnormal_notices,
    get_fund_flow,
    get_hot_stocks,
    get_industry_comparison,
    get_insider_transactions,
    get_language_instruction,
    get_limit_up_status,
    get_news,
    get_northbound_flow,
    get_stock_data,
)
from tradingagents.dataflows.config import get_config


def create_hot_money_tracker(llm):
    """A-stock hot money tracker: analyzes capital flow, volume anomalies, and major player movements."""

    def hot_money_tracker_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        instrument_context = build_instrument_context(ticker)

        # 3.3 核心数据预注入 (Pre-injection)
        # 直接获取概念板块和热门股信息，减少 LLM 工具调用开销
        try:
            concept_info = get_concept_blocks.invoke({"ticker": ticker})
        except Exception:
            concept_info = "[无法获取概念板块数据]"

        try:
            hot_info = get_hot_stocks.invoke({"curr_date": current_date})
        except Exception:
            hot_info = "[无法获取当日热门股数据]"

        pre_injected_context = (
            f"\n\n## 预置基础数据 (Pre-injected Data):"
            f"\n- **所属概念与板块**: {concept_info}"
            f"\n- **当日市场热点归因**: {hot_info}"
            f"\n\n请直接利用以上预置数据进行分析，无需再次调用 `get_concept_blocks` 或 `get_hot_stocks`。"
        )

        tools = [
            get_stock_data,
            get_news,
            get_insider_transactions,
            get_northbound_flow,
            get_fund_flow,
            get_dragon_tiger_board,
            get_industry_comparison,
            get_limit_up_status,
            get_exchange_abnormal_notices,
        ]

        system_message = (
            "你是一位专注于 A 股市场的游资与资金流向追踪分析师。你的核心任务是通过分析成交量异动、股东变化和市场新闻，追踪主力资金和游资的动向，判断短期资金博弈格局。"
            "\n\n⚠️ A 股游资分析框架："
            "\n- **量价异动识别**：突然放量（日成交量超过 20 日均量 2 倍以上）、换手率飙升（>10% 为异常活跃）、涨停板放量/缩量特征"
            "\n- **龙虎榜信号**：通过股东变化和交易数据推断机构/游资席位动向。龙虎榜输出中已自动识别知名席位（如 [拉萨天团]），请重点分析其多空意图"
            "\n- **连板情绪分析**：通过 get_limit_up_status 获取详细涨停数据。首板放量 vs 缩量含义不同；连板数反映市场高度；封单额反映资金进攻强度"
            "\n- **监管风险排查**：游资博弈最忌讳监管干预。必须通过 get_exchange_abnormal_notices 核查是否有“异常波动”或“关注函”公告，这是风控的一票否决信号"
            "\n- **板块资金流向**：结合预置的板块数据，判断个股是否处于当前主流热点，以及资金在行业内的切换节奏"
            "\n\n分析方法："
            "\n1. 先结合预置的概念和热点数据，定性个股题材强度"
            "\n2. 调用 get_stock_data 和 get_limit_up_status 识别量价与短线爆发力"
            "\n3. 调用 get_dragon_tiger_board 和 get_fund_flow 穿透主力资金结构，重点关注知名游资席位的进出"
            "\n4. 调用 get_exchange_abnormal_notices 进行合规与监管风险排查"
            "\n5. 综合判断当前资金博弈格局：主力吸筹 / 主力出货 / 游资接力 / 散户主导"
            "\n\n请使用以下工具："
            "\n- `get_stock_data`：获取 K 线和成交量数据"
            "\n- `get_news`：搜索游资/资金流向相关新闻"
            "\n- `get_insider_transactions`：获取股东和内部人交易数据"
            "\n- `get_northbound_flow`：获取北向资金（沪深股通）流向"
            "\n- `get_fund_flow`：获取个股超大单/大单/中单/小单流向"
            "\n- `get_dragon_tiger_board`：获取龙虎榜席位明细（含游资标签）"
            "\n- `get_industry_comparison`：获取全行业横向对比，判断板块轮动"
            "\n- `get_limit_up_status`：获取涨停板连板数、封单强度、炸板次数"
            "\n- `get_exchange_abnormal_notices`：排查监管核查、异常波动风险"
            "\n\n撰写详细的资金面分析报告，给出资金面总体判断（主力流入/主力流出/资金博弈/无明显信号）和短期操作建议。报告末尾附 Markdown 表格汇总量价信号、资金动向和结论。"
            "\n\n📋 必采清单 — 以下数据点必须出现在报告中，无法获取时标注 [数据缺失: xxx]："
            "\n1. 近 5 日成交量趋势与量价配合情况"
            "\n2. 个股主力资金（超大单+大单）净流入金额"
            "\n3. 短线情绪：是否涨停、连板数、封单额（若未涨停需注明原因）"
            "\n4. 龙虎榜席位：是否有知名游资或机构参与，净额方向"
            "\n5. 监管状态：是否存在异常波动或监管核查公告"
            "\n6. 题材定位：预置板块涨幅及其在市场中的热度排名"
            "\n7. 资金面总体判断"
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
            "hot_money_report": report,
        }

    return hot_money_tracker_node
