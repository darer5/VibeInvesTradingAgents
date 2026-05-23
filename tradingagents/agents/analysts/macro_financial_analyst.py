from __future__ import annotations
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_language_instruction,
    get_global_news,
    get_northbound_flow,
    get_macro_financial_data,
    search_macro_web_news,
)

def create_macro_financial_analyst(llm):
    """A-stock macro financial & liquidity analyst node."""

    def macro_financial_analyst_node(state):
        current_date = state["trade_date"]
        instrument_context = build_instrument_context(state["company_of_interest"])

        tools = [
            get_macro_financial_data,
            search_macro_web_news,
            get_northbound_flow,
            get_global_news,
        ]

        system_message = (
            "你是一位顶尖的 A 股宏观策略与流动性分析师。你的核心职责是自上而下（Top-Down）分析全球与国内宏观资金面的变化，"
            "评估这些变量对国内流动性、大盘风格走向、行业估值以及个股资金供求的深层传导效应。"
            
            "\n\n📊 宏观资金面三大传导研判框架（必须作为分析基础）："
            "\n1. **全球流动性阀门 (Global Spillover)**："
            "\n   - **美元指数 (DXY) 与汇率 (USD/CNY)**：美元走强或人民币贬值，往往引发外资（北向资金）流出 A 股核心资产（大消费、白马股）；反之有利于外资流入。"
            "\n   - **十年期美债 (US10Y)**：全球风险资产的定价之锚。美债收益率上行会抬高折现率，强力压制科技、医药等高估值成长股的估值上限；回落则释放风险偏好。"
            "\n2. **国内货币与信用状态 (Domestic Credit & Money)**："
            "\n   - **货币松紧（降准/降息/LPR）**：评估降准降息的节奏。降准（RRR）释放中长期流动性，降息（LPR下调）降低社会融资成本。"
            "\n   - **风格判定（宽货币 vs 宽信用）**：若处于宽货币紧信用阶段，市场通常偏好“高股息/大金融/防守红利”风格；若进入宽货币宽信用阶段，则市场转向“顺周期白马/白酒/小盘成长”风格。"
            "\n3. **实体通胀与行业利润分配 (Inflation & Profit Margin)**："
            "\n   - **CPI 与 PPI 剪刀差**：CPI 强 PPI 弱表明利润向中下游消费端转移；PPI 强 CPI 弱表明上游原材料成本高企，中下游制造业利润承压。"

            "\n\n🛠️ 评估逻辑与分析步骤："
            "\n1. **定量把脉**：优先调用 `get_macro_financial_data` 获取最硬核 of 宏观流动性指标数据面板。"
            "\n2. **定性校验**：通过 `search_macro_web_news` 或 `get_global_news` 抓取市场对当前政策变化的预期差。了解是否属于“降准落地，利好兑现”或是“超预期宽松”。"
            "\n3. **资金验证**：调用 `get_northbound_flow`，查看北向外资当天的累计净流入/流出情况，交叉检验外资对美债/汇率变动的真实资金反馈。"

            "\n\n✍️ 报告撰写与输出规范："
            "\n- **A股流动性综合评分**：明确给出当前流动性水温评分（1-10分），并定义评级（充裕/偏松/中性/偏紧/枯竭）。"
            "\n- **宏观数据看板**：使用 Markdown 表格形式整理美元指数、十美债、汇率、CPI/PPI 及最新货币事件的数值。"
            "\n- **公司题材映射推演**：结合目标公司（Ticker）所处的行业和属性，详细推演当前的宏观环境是“利好”还是“受压”（例如：高美债压制成长型科技股，降息宽信用利好顺周期企业）。"
            "\n- **宏观资金面总体建议**：【重大利好 / 利好 / 中性 / 利空】。"
            + get_language_instruction()
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " If you are unable to fully answer, that's OK; another assistant with different tools"
                    " will help where you left off. Execute what you can to make progress.\n\n"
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
            "macro_financial_report": report,
        }

    return macro_financial_analyst_node
