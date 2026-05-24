import pytest
from tradingagents.graph.fund_graph import FundAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
import os
from dotenv import load_dotenv

# Load .env for API keys
load_dotenv()

def test_fund_analysis_smoke():
    """
    A simple smoke test to verify the fund analysis graph construction and execution.
    Note: This requires valid API keys and network access.
    """
    # Check if we have API keys
    if not os.getenv("OPENAI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
        pytest.skip("No API keys found, skipping integration test.")

    # Override config for testing
    config = DEFAULT_CONFIG.copy()
    if not os.getenv("OPENAI_API_KEY") and os.getenv("GOOGLE_API_KEY"):
        config["llm_provider"] = "google"
        config["deep_think_llm"] = "gemini-2.5-flash"
        config["quick_think_llm"] = "gemini-2.5-flash"
    
    graph = FundAgentsGraph(debug=True, config=config)
    
    # Test with a well-known fund: 005827 (易方达蓝筹精选)
    fund_code = "005827"
    
    print(f"Starting analysis for fund: {fund_code}")
    final_state = graph.run(fund_code=fund_code)
    
    print("\n--- Analyst Reports ---")
    print(f"Fund Manager Report: {final_state.get('fund_manager_report', 'Empty')[:200]}...")
    print(f"Fund Performance Report: {final_state.get('fund_performance_report', 'Empty')[:200]}...")
    print(f"Fund Portfolio Report: {final_state.get('fund_portfolio_report', 'Empty')[:200]}...")
    
    assert "fund_manager_report" in final_state
    assert "fund_performance_report" in final_state
    assert "fund_portfolio_report" in final_state
    assert "investment_plan" in final_state
    
    print("\n--- Final Investment Plan ---")
    print(final_state["investment_plan"])

if __name__ == "__main__":
    test_fund_analysis_smoke()
