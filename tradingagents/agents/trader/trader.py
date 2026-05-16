"""Trader: turns the Research Manager's investment plan into a concrete transaction proposal."""

from __future__ import annotations

import functools

from langchain_core.messages import AIMessage

from tradingagents.agents.schemas import TraderProposal, render_trader_proposal
from tradingagents.agents.utils.agent_utils import build_instrument_context
from tradingagents.agents.utils.structured import (
    bind_structured,
    invoke_structured_or_freetext,
)


def create_trader(llm):
    structured_llm = bind_structured(llm, TraderProposal, "Trader")

    def trader_node(state, name):
        company_name = state["company_of_interest"]
        instrument_context = build_instrument_context(company_name)
        investment_plan = state["investment_plan"]

        # Collect A-stock specific analyst reports
        policy_report = state.get("policy_report", "")
        hot_money_report = state.get("hot_money_report", "")
        lockup_report = state.get("lockup_report", "")

        # Build optional A-stock context block
        astock_context_parts = []
        if policy_report:
            astock_context_parts.append(f"Policy Analysis Report:\n{policy_report}")
        if hot_money_report:
            astock_context_parts.append(f"Hot Money / Capital Flow Report:\n{hot_money_report}")
        if lockup_report:
            astock_context_parts.append(f"Lockup Expiry / Insider Reduction Report:\n{lockup_report}")
        astock_context = "\n\n".join(astock_context_parts)

        messages = [
            {
                "role": "system",
                "content": (
                    "你是一名专门从事 A 股（中国大陆）股票的交易员。 "
                    "将研究主管的投资计划转化为具体的、可执行的交易建议。 "
                    "你必须考虑 A 股的交易约束：\n"
                    "- T+1 结算：今天买入的股票直到下一个交易日才能卖出\n"
                    "- 每日涨跌幅限制：主板 ±10%，科创板/创业板 ±20%，ST 股票 ±5%\n"
                    "- 最小交易单位：100 股（一手，主板）或 200 股（科创板/创业板）\n"
                    "- 交易时间：09:30-11:30，13:00-15:00（北京时间）\n"
                    "将你的理由锚定在分析师报告和研究计划中。 "
                    "明确入场价、止损位和仓位大小。"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"基于分析师团队（包括市场、情绪、新闻、基本面、政策、资金流向和解禁减持专家）的综合分析，"
                    f"这是针对 {company_name} 的投资计划。\n\n"
                    f"{instrument_context}\n\n"
                    f"建议的投资计划：\n{investment_plan}\n\n"
                    + (f"额外的 A 股分析师上下文：\n{astock_context}\n\n" if astock_context else "")
                    + "利用这些见解来制定精准的交易建议。"
                ),
            },
        ]

        trader_plan = invoke_structured_or_freetext(
            structured_llm,
            llm,
            messages,
            render_trader_proposal,
            "Trader",
        )

        return {
            "messages": [AIMessage(content=trader_plan)],
            "trader_investment_plan": trader_plan,
            "sender": name,
        }

    return functools.partial(trader_node, name="Trader")
