import pytest
from tradingagents.agents.utils.agent_states import AgentState
from tradingagents.graph.conditional_logic import ConditionalLogic
from langchain_core.messages import AIMessage

def test_macro_financial_router_with_tool_calls():
    logic = ConditionalLogic(max_debate_rounds=3, max_risk_discuss_rounds=3)
    # 模拟包含工具调用的 LLM 输出
    msg_with_tool = AIMessage(
        content="",
        tool_calls=[{"name": "get_macro_financial_data", "args": {"curr_date": "2024-03-15"}, "id": "1"}]
    )
    state = {"messages": [msg_with_tool]}
    res = logic.should_continue_macro_financial(state)
    assert res == "tools_macro_financial"

def test_macro_financial_router_completed():
    logic = ConditionalLogic(max_debate_rounds=3, max_risk_discuss_rounds=3)
    # 模拟没有工具调用的普通分析报告输出
    msg_report = AIMessage(content="报告已生成")
    state = {"messages": [msg_report]}
    res = logic.should_continue_macro_financial(state)
    assert res == "Msg Clear Macro_financial"
