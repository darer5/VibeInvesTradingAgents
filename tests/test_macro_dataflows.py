import pytest
from tradingagents.dataflows.a_stock import get_macro_financial_data, get_macro_web_news

def test_get_macro_financial_data_offline_fallback():
    # 测试离线状态下获取 2024-03-15 的宏观数据
    res = get_macro_financial_data("2024-03-15")
    assert "## 宏观流动性定量面板" in res
    assert "DXY" in res
    assert "104.2" in res
    assert "US10Y" in res
    assert "4.25" in res
    assert "CPI" in res

def test_get_macro_web_news_offline_fallback():
    # 测试离线状态下获取 2024-03-15 关于降准的新闻
    res = get_macro_web_news("2024-03-15", "降准")
    assert "存款准备金率" in res or "CPI" in res
