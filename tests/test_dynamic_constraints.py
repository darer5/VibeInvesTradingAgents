import pytest
from tradingagents.agents.utils.agent_utils import build_instrument_context

def test_astock_constraints_mainboard():
    # 600519.SS (Shanghai Mainboard)
    context = build_instrument_context("600519.SS")
    assert "A 股 主板 交易约束" in context
    assert "每日涨跌幅限制：±10%" in context
    assert "最小交易单位：100 股（1 手）" in context

def test_astock_constraints_star_market():
    # 688017.SS (STAR Market / 科创板)
    context = build_instrument_context("688017.SS")
    assert "A 股 科创板 交易约束" in context
    assert "每日涨跌幅限制：±20%" in context
    assert "最小交易单位：200 股" in context

def test_astock_constraints_chi_next():
    # 300750.SZ (ChiNext / 创业板)
    context = build_instrument_context("300750.SZ")
    assert "A 股 创业板 交易约束" in context
    assert "每日涨跌幅限制：±20%" in context
    assert "最小交易单位：100 股（1 手）" in context

def test_astock_constraints_beijing():
    # 833454.BJ (Beijing Stock Exchange / 北交所)
    context = build_instrument_context("833454.BJ")
    assert "A 股 北交所 交易约束" in context
    assert "每日涨跌幅限制：±30%" in context
    assert "最小交易单位：100 股" in context

def test_non_astock_constraints():
    # AAPL (US Stock)
    context = build_instrument_context("AAPL")
    assert "A 股" not in context
    assert "交易约束" not in context
