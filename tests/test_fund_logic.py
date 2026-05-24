from __future__ import annotations
import pytest
from unittest.mock import MagicMock, patch
import pandas as pd
from tradingagents.dataflows.fund_screener_data import evaluate_4433_rule, get_fund_profile

def test_evaluate_4433_rule_logic():
    """Test the mathematical evaluation of 4433 rule with mocked data."""
    
    # Mock return for get_fund_profile
    mock_profile = {
        "基金代码": "005827",
        "基金名称": "易方达蓝筹精选",
        "基金类型": "混合型",
        "基金经理": "张坤"
    }
    
    # Mock rankings data
    # Create a dataframe with 100 funds
    data = []
    for i in range(100):
        data.append({
            "基金代码": f"{i:06d}",
            "近1年": f"{100-i}%",
            "近2年": f"{100-i}%",
            "近3年": f"{100-i}%",
            "今年来": f"{100-i}%",
            "近6月": f"{100-i}%",
            "近3月": f"{100-i}%"
        })
    
    # Add our target fund at rank 5 (top 5%)
    data[5] = {
        "基金代码": "005827",
        "近1年": "95%",
        "近2年": "95%",
        "近3年": "95%",
        "今年来": "95%",
        "近6月": "95%",
        "近3月": "95%"
    }
    
    df_rank = pd.DataFrame(data)
    
    with patch("tradingagents.dataflows.fund_screener_data.get_fund_profile", return_value=mock_profile):
        with patch("akshare.fund_open_fund_rank_em", return_value=df_rank):
            result = evaluate_4433_rule("005827")
            assert "✅ 通过" in result
            assert "排名 6/100" in result
            assert "(6.00%)" in result

def test_evaluate_4433_rule_fail():
    """Test failure case for 4433 rule."""
    
    mock_profile = {
        "基金代码": "111111",
        "基金类型": "混合型"
    }
    
    # Target fund at rank 50 (top 50%) - should fail 4433 (which requires top 25%/33%)
    data = []
    for i in range(100):
        data.append({
            "基金代码": f"{i:06d}",
            "近1年": 100-i,
            "近2年": 100-i,
            "近3年": 100-i,
            "今年来": 100-i,
            "近6月": 100-i,
            "近3月": 100-i
        })
    data[50] = {
        "基金代码": "111111",
        "近1年": 50,
        "近2年": 50,
        "近3年": 50,
        "今年来": 50,
        "近6月": 50,
        "近3月": 50
    }
    df_rank = pd.DataFrame(data)
    
    with patch("tradingagents.dataflows.fund_screener_data.get_fund_profile", return_value=mock_profile):
        with patch("akshare.fund_open_fund_rank_em", return_value=df_rank):
            result = evaluate_4433_rule("111111")
            assert "❌ 未通过" in result
            assert "未通过" in result

if __name__ == "__main__":
    pytest.main([__file__])
