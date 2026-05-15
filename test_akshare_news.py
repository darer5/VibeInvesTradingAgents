import akshare as ak
try:
    df = ak.stock_news_em(symbol="002028")
    print(df.head())
except Exception as e:
    print(f"FAILED: {type(e).__name__}: {e}")
