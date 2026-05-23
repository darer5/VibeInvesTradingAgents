from __future__ import annotations

# TradingAgents/graph/conditional_logic.py

from tradingagents.agents.utils.agent_states import AgentState


class ConditionalLogic:
    """Handles conditional logic for determining graph flow."""

    def __init__(self, max_debate_rounds=1, max_risk_discuss_rounds=1):
        """Initialize with configuration parameters."""
        self.max_debate_rounds = max_debate_rounds
        self.max_risk_discuss_rounds = max_risk_discuss_rounds

    def should_continue_market(self, state: AgentState):
        """Determine if market analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_market"
        return "Msg Clear Market"

    def should_continue_social(self, state: AgentState):
        """Determine if social media analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_social"
        return "Msg Clear Social"

    def should_continue_news(self, state: AgentState):
        """Determine if news analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_news"
        return "Msg Clear News"

    def should_continue_fundamentals(self, state: AgentState):
        """Determine if fundamentals analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_fundamentals"
        return "Msg Clear Fundamentals"

    def should_continue_policy(self, state: AgentState):
        """Determine if policy analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_policy"
        return "Msg Clear Policy"

    def should_continue_macro_financial(self, state: AgentState):
        """Determine if macro financial analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_macro_financial"
        return "Msg Clear Macro_financial"

    def should_continue_hot_money(self, state: AgentState):
        """Determine if hot money tracking should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_hot_money"
        return "Msg Clear Hot_money"

    def should_continue_lockup(self, state: AgentState):
        """Determine if lockup/reduction analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools_lockup"
        return "Msg Clear Lockup"

    def should_continue_fund_manager(self, state: AgentState):
        """Determine if fund manager analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return "msg_clear_manager"

    def should_continue_fund_performance(self, state: AgentState):
        """Determine if fund performance analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return "msg_clear_performance"

    def should_continue_fund_portfolio(self, state: AgentState):
        """Determine if fund portfolio analysis should continue."""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return "msg_clear_portfolio"

    def should_continue_debate(self, state: AgentState) -> str:
        """Determine if debate should continue.
        
        Structured Flow (Courtroom Model):
        Phase 1: Bull Opening -> Bear Opening
        Phase 2: Bull Rebuttal -> Bear Rebuttal
        Phase 3: Research Manager
        """
        debate = state["investment_debate_state"]
        bull_opening = debate.get("bull_opening")
        bear_opening = debate.get("bear_opening")
        bull_rebuttal = debate.get("bull_rebuttal")
        bear_rebuttal = debate.get("bear_rebuttal")

        # Start with Bull Opening
        if not bull_opening:
            return "Bull Researcher"
        
        # Then Bear Opening
        if not bear_opening:
            return "Bear Researcher"
        
        # Then Bull Rebuttal (Phase 2)
        if not bull_rebuttal:
            return "Bull Researcher"
        
        # Then Bear Rebuttal
        if not bear_rebuttal:
            return "Bear Researcher"

        # End debate
        return "Research Manager"

    def should_continue_risk_analysis(self, state: AgentState) -> str:
        """Determine if risk analysis should continue."""
        risk_state = state["risk_debate_state"]
        latest_speaker = risk_state.get("latest_speaker", "")

        # 3 rounds of back-and-forth between 3 agents (total 9 analyst turns + 1 extractor)
        if risk_state.get("count", 0) >= 3 * self.max_risk_discuss_rounds:
            return "Portfolio Manager"

        if latest_speaker == "Extractor":
            return "Conservative Analyst"
        if latest_speaker == "Conservative":
            return "Aggressive Analyst"
        if latest_speaker == "Aggressive":
            return "Neutral Analyst"
        if latest_speaker == "Neutral":
            return "Conservative Analyst"
            
        # Fallback if somehow latest_speaker is empty (should go to Extractor first)
        return "Risk Extractor"
