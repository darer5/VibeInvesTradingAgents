from __future__ import annotations

from langchain_core.tools import tool
from typing import Annotated
from tradingagents.dataflows.interface import route_to_vendor

@tool
def get_indicators(
    symbol: Annotated[str, "ticker symbol of the company"],
    indicator: Annotated[str, "technical indicator to get the analysis and report of"],
    curr_date: Annotated[str, "The current trading date you are trading on, YYYY-mm-dd"],
    look_back_days: Annotated[int, "how many days to look back"] = 30,
) -> str:
    """
    Retrieve a single technical indicator for a given ticker symbol.
    Uses the configured technical_indicators vendor.
    Args:
        symbol (str): Ticker symbol of the company, e.g. AAPL, TSM
        indicator (str): A single technical indicator name, e.g. 'rsi', 'macd'. Call this tool once per indicator.
        curr_date (str): The current trading date you are trading on, YYYY-mm-dd
        look_back_days (int): How many days to look back, default is 30
    Returns:
        str: A formatted dataframe containing the technical indicators for the specified ticker symbol and indicator.
    """
    # LLMs sometimes pass multiple indicators as a comma-separated string;
    # split and process each individually.
    indicators = [i.strip().lower() for i in indicator.split(",") if i.strip()]
    results = []
    for ind in indicators:
        try:
            results.append(route_to_vendor("get_indicators", symbol, ind, curr_date, look_back_days))
        except ValueError as e:
            results.append(str(e))
    return "\n\n".join(results)


@tool
def get_technical_snapshot(
    symbol: Annotated[str, "ticker symbol of the company"],
    curr_date: Annotated[str, "The current trading date, YYYY-mm-dd"],
) -> str:
    """
    Get a comprehensive technical summary (MA, MACD, RSI, BOLL) in one call.
    Use this tool FIRST to get a high-level overview of the stock's technical state.
    Args:
        symbol (str): Ticker symbol of the company, e.g. 600519
        curr_date (str): The current trading date, YYYY-mm-dd
    Returns:
        str: A formatted report containing trend, momentum, volatility, and volume analysis.
    """
    return route_to_vendor("get_technical_snapshot", symbol, curr_date)


@tool
def get_candlestick_patterns(
    symbol: Annotated[str, "ticker symbol of the company"],
    curr_date: Annotated[str, "The current trading date, YYYY-mm-dd"],
) -> str:
    """
    Identify key candlestick patterns (Engulfing, Star, Hammer, Doji, Gaps).
    Use this to detect potential trend reversals or continuations.
    Args:
        symbol (str): Ticker symbol of the company, e.g. 600519
        curr_date (str): The current trading date, YYYY-mm-dd
    Returns:
        str: A report identifying detected patterns with brief interpretations.
    """
    return route_to_vendor("get_candlestick_patterns", symbol, curr_date)


@tool
def get_volume_and_support(
    symbol: Annotated[str, "ticker symbol of the company"],
    curr_date: Annotated[str, "The current trading date, YYYY-mm-dd"],
) -> str:
    """
    Analyze volume trends (Volume Ratio), price deviation (BIAS), and identify 60-day Support/Resistance levels.
    Use this to identify potential entries/exits based on price floors/ceilings and liquidity.
    Args:
        symbol (str): Ticker symbol of the company, e.g. 600519
        curr_date (str): The current trading date, YYYY-mm-dd
    Returns:
        str: A report containing Volume Ratio, BIAS, and Support/Resistance levels.
    """
    return route_to_vendor("get_volume_and_support", symbol, curr_date)
