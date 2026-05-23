from __future__ import annotations

import functools
import logging
import traceback
from langchain_core.messages import HumanMessage, RemoveMessage

logger = logging.getLogger(__name__)

def safe_node(node_func, report_field=None):
    """Decorator to catch exceptions in agent nodes and return a graceful error report."""
    @functools.wraps(node_func)
    def wrapper(state, *args, **kwargs):
        try:
            return node_func(state, *args, **kwargs)
        except Exception as e:
            # Concise error logging for production; full traceback available in DEBUG level
            node_name = node_func.__name__
            logger.error(f"Node '{node_name}' failed: {type(e).__name__}: {e}")
            logger.debug(traceback.format_exc())
            
            result = {}
            if report_field:
                result[report_field] = (
                    f"⚠️ **分析出错**: {type(e).__name__}\n\n"
                    f"该节点在执行过程中遇到异常，分析已跳过。请检查系统日志以获取更多详细信息。\n\n"
                    f"错误摘要: {e}"
                )
            
            # Ensure we return a dict to merge with state
            return result
    return wrapper

# Import tools from separate utility files
from tradingagents.agents.utils.core_stock_tools import (
    get_stock_data
)
from tradingagents.agents.utils.technical_indicators_tools import (
    get_indicators,
    get_technical_snapshot,
    get_candlestick_patterns,
    get_volume_and_support,
)
from tradingagents.agents.utils.fundamental_data_tools import (
    get_fundamentals,
    get_financial_health_snapshot,
    get_balance_sheet,
    get_cashflow,
    get_income_statement
)
from tradingagents.agents.utils.news_data_tools import (
    get_news,
    get_insider_transactions,
    get_global_news,
    get_social_sentiment,
    get_reduction_announcements,
)
from tradingagents.agents.utils.signal_data_tools import (
    get_profit_forecast,
    get_hot_stocks,
    get_northbound_flow,
    get_concept_blocks,
    get_fund_flow,
    get_dragon_tiger_board,
    get_lockup_expiry,
    get_industry_comparison,
    get_limit_up_status,
    get_exchange_abnormal_notices,
    get_macro_financial_data,
    search_macro_web_news,
)


def get_language_instruction() -> str:
    """Return a prompt instruction for the configured output language.

    Returns empty string when English (default), so no extra tokens are used.
    Only applied to user-facing agents (analysts, portfolio manager).
    Internal debate agents stay in English for reasoning quality.
    """
    from tradingagents.dataflows.config import get_config
    lang = get_config().get("output_language", "English")
    if lang.strip().lower() == "english":
        return ""
    return f" Write your entire response in {lang}."


def build_instrument_context(ticker: str) -> str:
    """Describe the exact instrument so agents preserve exchange-qualified tickers."""
    base_context = (
        f"The instrument to analyze is `{ticker}`. "
        "Use this exact ticker in every tool call, report, and recommendation, "
        "preserving any exchange suffix (e.g. `.TO`, `.L`, `.HK`, `.T`).\n"
    )

    # Add dynamic A-stock constraints based on the ticker
    astock_constraints = ""
    # Normalize ticker for check: handle both suffix and prefix
    is_astock = (
        ticker.endswith((".SS", ".SZ", ".BJ")) or 
        ticker.startswith(("6", "3", "0", "4", "8"))
    )
    
    if is_astock:
        limit = "±10%"
        min_qty = "100 股（1 手）"
        board = "主板"

        # Check specific boards
        if ticker.startswith("688"):
            limit = "±20%"
            min_qty = "200 股"
            board = "科创板"
        elif ticker.startswith("300"):
            limit = "±20%"
            min_qty = "100 股（1 手）"
            board = "创业板"
        elif ticker.endswith(".BJ") or ticker.startswith(("4", "8")):
            limit = "±30%"
            min_qty = "100 股"
            board = "北交所"

        astock_constraints = (
            f"\n**A 股 {board} 交易约束**（必须纳入你的决策考量）：\n"
            f"- T+1 结算：今天买入的股票直到下一个交易日才能卖出。\n"
            f"- 每日涨跌幅限制：{limit}（ST 股票为 ±5%）。\n"
            f"- 最小交易单位：{min_qty}。\n"
            f"- 交易时间：09:30-11:30，13:00-15:00（北京时间）。\n"
            f"- ST/退市风险：ST 或 *ST 状态发出监管警示；请据此调整仓位大小。\n"
            f"- 融资融券资格：并非所有 A 股都具有两融资格；除非特别说明，否则假设仅限现金交易。\n"
        )

    return base_context + astock_constraints

def create_msg_delete():
    def delete_messages(state):
        """Clear all messages by referencing their exact IDs, and add placeholder for compatibility."""
        import uuid
        messages = state.get("messages", [])
        removals = [RemoveMessage(id=m.id) for m in messages if hasattr(m, 'id') and m.id]
        placeholder = HumanMessage(content="Continue", id=str(uuid.uuid4()))
        return {"messages": removals + [placeholder]}

    return delete_messages


        
