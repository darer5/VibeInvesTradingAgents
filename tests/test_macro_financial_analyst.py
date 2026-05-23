import pytest
from tradingagents.agents.analysts.macro_financial_analyst import create_macro_financial_analyst
from langchain_core.messages import AIMessage, HumanMessage

from langchain_core.runnables import Runnable

class FakeLLM(Runnable):
    def bind_tools(self, tools):
        return self
    def invoke(self, messages, config=None, **kwargs):
        # 模拟智能体在接收 tools 绑定后，调用完毕直接输出分析报告
        return AIMessage(content="最终交易建议: **持有**\nA股流动性综合评分: 7分 (偏松)\n- DXY: 104.2\n- US10Y: 4.25%\n宏观面总体建议：利好。")

def test_create_macro_financial_analyst():
    fake_llm = FakeLLM()
    node = create_macro_financial_analyst(fake_llm)
    state = {
        "trade_date": "2024-03-15",
        "company_of_interest": "600519.SS",
        "messages": [HumanMessage(content="分析茅台宏观资金面")]
    }
    res = node(state)
    assert "macro_financial_report" in res
    assert "流动性综合评分" in res.get("macro_financial_report")
