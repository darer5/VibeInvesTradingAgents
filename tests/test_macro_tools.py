import pytest
from tradingagents.agents.utils.signal_data_tools import get_macro_financial_data, search_macro_web_news

def test_langchain_tools_metadata():
    # 验证定量宏观数据工具
    assert get_macro_financial_data.name == "get_macro_financial_data"
    assert "DXY" in get_macro_financial_data.description or "美元指数" in get_macro_financial_data.description
    
    # 验证定性 Web 宏观新闻检索工具
    assert search_macro_web_news.name == "search_macro_web_news"
    assert "query" in search_macro_web_news.description or "检索" in search_macro_web_news.description
