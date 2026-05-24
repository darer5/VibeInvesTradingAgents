# tradingagents/graph/fund_graph.py

import logging
import os
from datetime import datetime
from typing import Dict, Any, Tuple, List, Optional
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode

from tradingagents.llm_clients import create_llm_client
from tradingagents.agents import *
from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.agents.utils.agent_states import AgentState
from tradingagents.dataflows.config import set_config

# Import fund tools
from tradingagents.agents.utils.fund_data_tools import (
    get_fund_profile,
    get_fund_rankings,
    get_fund_manager_info,
    evaluate_4433_rule,
    get_fund_drawdown_stats,
    get_portfolio_penetration,
)

from .checkpointer import checkpoint_step, clear_checkpoint, get_checkpointer, thread_id
from .setup import GraphSetup
from .conditional_logic import ConditionalLogic

logger = logging.getLogger(__name__)

class FundAgentsGraph:
    """Graph orchestration for Mutual Fund Research with Debate and Risk Management."""

    def __init__(
        self,
        debug=False,
        config: Dict[str, Any] = None,
        callbacks: Optional[List] = None,
    ):
        self.debug = debug
        self.config = config or DEFAULT_CONFIG
        self.callbacks = callbacks or []
        set_config(self.config)

        llm_kwargs = {}
        if self.callbacks:
            llm_kwargs["callbacks"] = self.callbacks

        # Extract provider-specific configuration
        provider = self.config.get("llm_provider", "").lower()
        if self.config.get("api_key"):
            llm_kwargs["api_key"] = self.config["api_key"]

        if provider == "google":
            thinking_level = self.config.get("google_thinking_level")
            if thinking_level:
                llm_kwargs["thinking_level"] = thinking_level
        elif provider == "openai":
            reasoning_effort = self.config.get("openai_reasoning_effort")
            if reasoning_effort:
                llm_kwargs["reasoning_effort"] = reasoning_effort
        elif provider == "anthropic":
            effort = self.config.get("anthropic_effort")
            if effort:
                llm_kwargs["effort"] = effort

        self.deep_thinking_llm = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["deep_think_llm"],
            base_url=self.config.get("backend_url"),
            **llm_kwargs,
        ).get_llm()
        self.quick_thinking_llm = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["quick_think_llm"],
            base_url=self.config.get("backend_url"),
            **llm_kwargs,
        ).get_llm()

        self.conditional_logic = ConditionalLogic(
            max_debate_rounds=self.config.get("max_debate_rounds", 1),
            max_risk_discuss_rounds=self.config.get("max_risk_discuss_rounds", 1),
        )

        self.workflow = StateGraph(AgentState)
        self._build_graph()

    def _build_graph(self):
        # 1. Define Nodes
        from tradingagents.agents.utils.agent_utils import safe_node
        
        # Fund Analysts (Wrapped with safe_node for robustness)
        fund_manager_node = safe_node(
            create_fund_manager_analyst(self.deep_thinking_llm),
            report_field="fund_manager_report"
        )
        fund_performance_node = safe_node(
            create_fund_performance_analyst(self.deep_thinking_llm),
            report_field="fund_performance_report"
        )
        fund_portfolio_node = safe_node(
            create_fund_portfolio_analyst(self.deep_thinking_llm),
            report_field="fund_portfolio_report"
        )
        
        # Message Clear Nodes
        from tradingagents.agents.utils.agent_utils import create_msg_delete
        msg_clear_manager = create_msg_delete()
        msg_clear_performance = create_msg_delete()
        msg_clear_portfolio = create_msg_delete()

        # Dedicated Tools Nodes to resolve parallel routing conflict in LangGraph
        tools_manager = ToolNode([get_fund_profile, get_fund_manager_info])
        tools_performance = ToolNode([evaluate_4433_rule, get_fund_drawdown_stats])
        tools_portfolio = ToolNode([get_fund_profile, get_portfolio_penetration])
        
        # Quality Gate
        quality_gate_node = safe_node(
            create_quality_gate(self.quick_thinking_llm),
            report_field="data_quality_summary"
        )

        # Conflict Extractor
        from tradingagents.agents.utils.conflict_extractor import create_conflict_extractor
        conflict_extractor_node = create_conflict_extractor(self.deep_thinking_llm)
        
        # Researchers & Manager
        bull_researcher_node = create_bull_researcher(self.quick_thinking_llm)
        bear_researcher_node = create_bear_researcher(self.quick_thinking_llm)
        research_manager_node = create_research_manager(self.deep_thinking_llm)
        
        # Decision & Risk Layer
        trader_node = create_trader(self.quick_thinking_llm)
        risk_extractor_node = create_risk_extractor(self.quick_thinking_llm)
        aggressive_analyst = create_aggressive_debator(self.quick_thinking_llm)
        neutral_analyst = create_neutral_debator(self.quick_thinking_llm)
        conservative_analyst = create_conservative_debator(self.quick_thinking_llm)
        portfolio_manager_node = create_portfolio_manager(self.deep_thinking_llm)

        # 2. Add Nodes to Workflow
        self.workflow.add_node("fund_manager", fund_manager_node)
        self.workflow.add_node("fund_performance", fund_performance_node)
        self.workflow.add_node("fund_portfolio", fund_portfolio_node)
        self.workflow.add_node("msg_clear_manager", msg_clear_manager)
        self.workflow.add_node("msg_clear_performance", msg_clear_performance)
        self.workflow.add_node("msg_clear_portfolio", msg_clear_portfolio)
        self.workflow.add_node("tools_manager", tools_manager)
        self.workflow.add_node("tools_performance", tools_performance)
        self.workflow.add_node("tools_portfolio", tools_portfolio)
        self.workflow.add_node("quality_gate", quality_gate_node)
        self.workflow.add_node("conflict_extractor", conflict_extractor_node)
        self.workflow.add_node("bull_researcher", bull_researcher_node)
        self.workflow.add_node("bear_researcher", bear_researcher_node)
        self.workflow.add_node("research_manager", research_manager_node)
        self.workflow.add_node("trader", trader_node)
        self.workflow.add_node("risk_extractor", risk_extractor_node)
        self.workflow.add_node("aggressive_analyst", aggressive_analyst)
        self.workflow.add_node("neutral_analyst", neutral_analyst)
        self.workflow.add_node("conservative_analyst", conservative_analyst)
        self.workflow.add_node("portfolio_manager", portfolio_manager_node)

        # 3. Define Edges
        self.workflow.set_entry_point("fund_manager")
        
        # fund_manager -> tools_manager OR msg_clear_manager (Explicitly mapped to prevent parallel routing conflicts)
        self.workflow.add_conditional_edges(
            "fund_manager",
            self.conditional_logic.should_continue_fund_manager,
            {
                "tools": "tools_manager",
                "msg_clear_manager": "msg_clear_manager"
            }
        )
        self.workflow.add_edge("tools_manager", "fund_manager")
        self.workflow.add_edge("msg_clear_manager", "fund_performance")

        # fund_performance -> tools_performance OR msg_clear_performance (Explicitly mapped)
        self.workflow.add_conditional_edges(
            "fund_performance",
            self.conditional_logic.should_continue_fund_performance,
            {
                "tools": "tools_performance",
                "msg_clear_performance": "msg_clear_performance"
            }
        )
        self.workflow.add_edge("tools_performance", "fund_performance")
        self.workflow.add_edge("msg_clear_performance", "fund_portfolio")

        # fund_portfolio -> tools_portfolio OR msg_clear_portfolio (Explicitly mapped)
        self.workflow.add_conditional_edges(
            "fund_portfolio",
            self.conditional_logic.should_continue_fund_portfolio,
            {
                "tools": "tools_portfolio",
                "msg_clear_portfolio": "msg_clear_portfolio"
            }
        )
        self.workflow.add_edge("tools_portfolio", "fund_portfolio")
        self.workflow.add_edge("msg_clear_portfolio", "quality_gate")
        
        # Transition to debate
        self.workflow.add_edge("quality_gate", "conflict_extractor")
        self.workflow.add_edge("conflict_extractor", "bull_researcher")
        
        # Debate routing
        self.workflow.add_conditional_edges(
            "bull_researcher",
            self.conditional_logic.should_continue_debate,
            {
                "Bear Researcher": "bear_researcher",
                "Bull Researcher": "bull_researcher",
                "Research Manager": "research_manager"
            }
        )

        self.workflow.add_conditional_edges(
            "bear_researcher",
            self.conditional_logic.should_continue_debate,
            {
                "Bull Researcher": "bull_researcher",
                "Bear Researcher": "bear_researcher",
                "Research Manager": "research_manager"
            }
        )

        # Manager -> Trader -> Risk Layer
        self.workflow.add_edge("research_manager", "trader")
        self.workflow.add_edge("trader", "risk_extractor")
        
        self.workflow.add_conditional_edges(
            "risk_extractor",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Conservative Analyst": "conservative_analyst",
                "Portfolio Manager": "portfolio_manager"
            }
        )

        # Risk debate routing
        self.workflow.add_conditional_edges(
            "aggressive_analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Neutral Analyst": "neutral_analyst",
                "Portfolio Manager": "portfolio_manager"
            }
        )
        self.workflow.add_conditional_edges(
            "neutral_analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Conservative Analyst": "conservative_analyst",
                "Portfolio Manager": "portfolio_manager"
            }
        )
        self.workflow.add_conditional_edges(
            "conservative_analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Aggressive Analyst": "aggressive_analyst",
                "Portfolio Manager": "portfolio_manager"
            }
        )

        self.workflow.add_edge("portfolio_manager", END)

        # Basic app without checkpointer for static initialization
        self.app = self.workflow.compile()

    def run(self, fund_code: str, trade_date: str = None):
        if not trade_date:
            trade_date = datetime.now().strftime("%Y-%m-%d")
            
        inputs = {
            "messages": [("human", f"请对基金 {fund_code} 进行深度投研分析。")],
            "company_of_interest": fund_code,
            "trade_date": trade_date,
            "analysis_type": "fund",
            "investment_debate_state": {
                "bull_opening": "",
                "bear_opening": "",
                "bull_rebuttal": "",
                "bear_rebuttal": "",
                "count": 0,
            },
            "risk_debate_state": {
                "identified_risks": "",
                "history": "",
                "aggressive_history": "",
                "neutral_history": "",
                "conservative_history": "",
                "latest_speaker": "",
                "current_aggressive_response": "",
                "current_neutral_response": "",
                "current_conservative_response": "",
                "count": 0,
            },
        }
        
        final_state = self.app.invoke(inputs)
        return final_state
