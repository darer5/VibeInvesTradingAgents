from __future__ import annotations

from langchain_core.tools import tool
from typing import Annotated, Optional
from tradingagents.dataflows.interface import route_to_vendor

@tool
def get_fund_profile(
    fund_code: Annotated[str, "6-digit fund code, e.g., 005827"],
) -> str:
    """
    Fetch comprehensive basic information for a specific fund.
    Includes: Name, Category, Manager, Inception Date, Size (AUM), Fees, Benchmark, and Risk Level.
    Essential as the first step for any fund analysis.
    """
    profile = route_to_vendor("get_fund_profile", fund_code)
    if not profile:
        return f"Could not find profile for fund {fund_code}."
    
    lines = [f"{k}: {v}" for k, v in profile.items()]
    return "\n".join(lines)

@tool
def get_fund_rankings(
    category: Annotated[str, "Fund category: 全部, 股票型, 混合型, 债券型, 指数型, QDII, LOF, FOF (default '全部')"] = "全部",
) -> str:
    """
    Fetch mutual fund rankings and return performance data for various periods (1w, 1m, 3m, 6m, 1y, 2y, 3y, YTD).
    Use this for broad screening or to see top performers in a category.
    """
    return route_to_vendor("get_fund_rankings", category)

@tool
def get_fund_manager_info(
    fund_code: Annotated[Optional[str], "6-digit fund code to find its current manager"] = None,
    manager_name: Annotated[Optional[str], "Specific manager name to look up"] = None,
) -> str:
    """
    Retrieve detailed information about a fund manager, including tenure, company, AUM, and best returns.
    Provide fund_code to automatically find the current manager, or manager_name for direct lookup.
    """
    return route_to_vendor("get_fund_manager_info", fund_code=fund_code, manager_name=manager_name)

@tool
def evaluate_4433_rule(
    fund_code: Annotated[str, "6-digit fund code, e.g., 005827"],
) -> str:
    """
    Strictly evaluate if a fund passes the 4433 selection criteria based on its category ranking.
    Checks top 1/4 rank for 1y, 2y, 3y, 5y, YTD, and top 1/3 for 6m, 3m.
    This is a quantitative 'hard filter' for performance consistency.
    """
    return route_to_vendor("evaluate_4433_rule", fund_code)

@tool
def get_fund_drawdown_stats(
    fund_code: Annotated[str, "6-digit fund code, e.g., 005827"],
) -> str:
    """
    Calculate maximum drawdown statistics and annualized returns for a specific fund using xalpha.
    Crucial for assessing downside risk and risk-adjusted performance.
    """
    return route_to_vendor("get_fund_drawdown_stats", fund_code)

@tool
def get_portfolio_penetration(
    fund_code: Annotated[str, "6-digit fund code, e.g., 005827"],
) -> str:
    """
    Analyze a fund's underlying stock holdings and industry concentration.
    Helps identify style drift and sector exposure risk.
    """
    return route_to_vendor("get_portfolio_penetration", fund_code)
