from __future__ import annotations

from .utils.agent_utils import create_msg_delete, safe_node
from .utils.agent_states import AgentState, InvestDebateState, RiskDebateState

from .analysts.fund_manager_analyst import create_fund_manager_analyst
from .analysts.fund_performance_analyst import create_fund_performance_analyst
from .analysts.fund_portfolio_analyst import create_fund_portfolio_analyst
from .analysts.fundamentals_analyst import create_fundamentals_analyst
from .analysts.hot_money_tracker import create_hot_money_tracker
from .analysts.lockup_watcher import create_lockup_watcher
from .analysts.market_analyst import create_market_analyst
from .analysts.news_analyst import create_news_analyst
from .analysts.policy_analyst import create_policy_analyst
from .analysts.social_media_analyst import create_social_media_analyst
from .analysts.macro_financial_analyst import create_macro_financial_analyst

from .quality_gate import create_quality_gate

from .researchers.bear_researcher import create_bear_researcher
from .researchers.bull_researcher import create_bull_researcher

from .risk_mgmt.aggressive_debator import create_aggressive_debator
from .risk_mgmt.conservative_debator import create_conservative_debator
from .risk_mgmt.neutral_debator import create_neutral_debator
from .risk_mgmt.risk_extractor import create_risk_extractor

from .managers.research_manager import create_research_manager
from .managers.portfolio_manager import create_portfolio_manager

from .trader.trader import create_trader

__all__ = [
    "AgentState",
    "create_msg_delete",
    "safe_node",
    "InvestDebateState",
    "RiskDebateState",
    "create_bear_researcher",
    "create_bull_researcher",
    "create_research_manager",
    "create_fund_manager_analyst",
    "create_fund_performance_analyst",
    "create_fund_portfolio_analyst",
    "create_fundamentals_analyst",
    "create_hot_money_tracker",
    "create_lockup_watcher",
    "create_market_analyst",
    "create_neutral_debator",
    "create_news_analyst",
    "create_aggressive_debator",
    "create_policy_analyst",
    "create_quality_gate",
    "create_portfolio_manager",
    "create_conservative_debator",
    "create_risk_extractor",
    "create_social_media_analyst",
    "create_trader",
    "create_macro_financial_analyst",
]
