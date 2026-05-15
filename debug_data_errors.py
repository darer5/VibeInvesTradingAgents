import os
import sys
import pandas as pd
from typing import Annotated
from datetime import datetime

# Add project root to path
sys.path.append(os.getcwd())

from tradingagents.dataflows.a_stock import get_stock_data, get_indicators, get_news

ticker = "002028"
trade_date = "2026-05-14"
start_date = "2026-04-14"
end_date = "2026-05-14"

print(f"--- Testing get_stock_data for {ticker} ---")
try:
    stock_data = get_stock_data(ticker, start_date, end_date)
    print("Stock data length:", len(stock_data))
    print("Stock data preview:", stock_data[:200])
except Exception as e:
    print(f"get_stock_data FAILED: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print(f"\n--- Testing get_indicators (rsi) for {ticker} ---")
try:
    indicators = get_indicators(ticker, "rsi", trade_date, 10)
    print("Indicators preview:", indicators[:200])
except Exception as e:
    print(f"get_indicators FAILED: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print(f"\n--- Testing get_news for {ticker} ---")
try:
    news = get_news(ticker, start_date, end_date)
    print("News preview:", news[:200])
except Exception as e:
    print(f"get_news FAILED: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
