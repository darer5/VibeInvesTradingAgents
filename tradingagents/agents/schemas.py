"""Pydantic schemas used by agents that produce structured output.

The framework's primary artifact is still prose: each agent's natural-language
reasoning is what users read in the saved markdown reports and what the
downstream agents read as context.  Structured output is layered onto the
three decision-making agents (Research Manager, Trader, Portfolio Manager)
so that:

- Their outputs follow consistent section headers across runs and providers
- Each provider's native structured-output mode is used (json_schema for
  OpenAI/xAI, response_schema for Gemini, tool-use for Anthropic)
- Schema field descriptions become the model's output instructions, freeing
  the prompt body to focus on context and the rating-scale guidance
- A render helper turns the parsed Pydantic instance back into the same
  markdown shape the rest of the system already consumes, so display,
  memory log, and saved reports keep working unchanged
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Shared rating types
# ---------------------------------------------------------------------------


class PortfolioRating(str, Enum):
    """5-tier rating used by the Research Manager and Portfolio Manager."""

    BUY = "买入"
    OVERWEIGHT = "增持"
    HOLD = "持有"
    UNDERWEIGHT = "减持"
    SELL = "卖出"


class RiskLevel(str, Enum):
    """5-tier risk level used by the Portfolio Manager."""

    EXTREME = "极高"
    HIGH = "高"
    MEDIUM = "中"
    LOW = "低"
    VERY_LOW = "极低"


class TraderAction(str, Enum):
    """3-tier transaction direction used by the Trader.

    The Trader's job is to translate the Research Manager's investment plan
    into a concrete transaction proposal: should the desk execute a Buy, a
    Sell, or sit on Hold this round.  Position sizing and the nuanced
    Overweight / Underweight calls happen later at the Portfolio Manager.
    """

    BUY = "买入"
    HOLD = "持有"
    SELL = "卖出"


# ---------------------------------------------------------------------------
# Research Manager
# ---------------------------------------------------------------------------


class ResearchPlan(BaseModel):
    """Structured investment plan produced by the Research Manager.

    Hand-off to the Trader: the recommendation pins the directional view,
    the rationale captures which side of the bull/bear debate carried the
    argument, and the strategic actions translate that into concrete
    instructions the trader can execute against.
    """

    recommendation: PortfolioRating = Field(
        description=(
            "投资建议。必须是 买入 / 增持 / 持有 / 减持 / 卖出 之一。只有在双方证据确实完全均衡时才保留 持有；否则应坚定支持更有说服力的一方。"
        ),
    )
    rationale: str = Field(
        description=(
            "对辩论双方核心观点的对话式总结，并以推导至最终建议的理由结尾。语气要自然，就像对团队成员说话一样。"
        ),
    )
    strategic_actions: str = Field(
        description=(
            "供交易员执行建议的具体步骤，包括与评级一致的仓位管理指引。"
        ),
    )


def render_research_plan(plan: ResearchPlan) -> str:
    """Render a ResearchPlan to markdown for storage and the trader's prompt context."""
    return "\n".join([
        f"**建议**: {plan.recommendation.value}",
        "",
        f"**理由**: {plan.rationale}",
        "",
        f"**战略行动**: {plan.strategic_actions}",
    ])


# ---------------------------------------------------------------------------
# Trader
# ---------------------------------------------------------------------------


class TraderProposal(BaseModel):
    """Structured transaction proposal produced by the Trader.

    The trader reads the Research Manager's investment plan and the analyst
    reports, then turns them into a concrete transaction: what action to
    take, the reasoning that justifies it, and the practical levels for
    entry, stop-loss, and sizing.
    """

    action: TraderAction = Field(
        description="交易动作。必须是 买入 / 持有 / 卖出 之一。",
    )
    reasoning: str = Field(
        description=(
            "采取此动作的理由，锚定分析师报告和研究计划。两到四句话。"
        ),
    )
    entry_price: Optional[float] = Field(
        default=None,
        description="以该标的报价币种计价的可选入场目标价。",
    )
    stop_loss: Optional[float] = Field(
        default=None,
        description="以该标的报价币种计价的可选止损价。",
    )
    position_sizing: Optional[str] = Field(
        default=None,
        description="可选的仓位指引，例如 '总仓位的 5%'。",
    )


def render_trader_proposal(proposal: TraderProposal) -> str:
    """Render a TraderProposal to markdown.

    The trailing ``最终交易建议: **买入/持有/卖出**`` line is
    preserved for backward compatibility with the analyst stop-signal text
    and any external code that greps for it.
    """
    parts = [
        f"**动作**: {proposal.action.value}",
        "",
        f"**理由**: {proposal.reasoning}",
    ]
    if proposal.entry_price is not None:
        parts.extend(["", f"**入场价**: {proposal.entry_price}"])
    if proposal.stop_loss is not None:
        parts.extend(["", f"**止损价**: {proposal.stop_loss}"])
    if proposal.position_sizing:
        parts.extend(["", f"**仓位控制**: {proposal.position_sizing}"])
    parts.extend([
        "",
        f"最终交易建议: **{proposal.action.value.upper()}**",
    ])
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Portfolio Manager
# ---------------------------------------------------------------------------


class PortfolioDecision(BaseModel):
    """Structured output produced by the Portfolio Manager.

    The model fills every field as part of its primary LLM call; no separate
    extraction pass is required. Field descriptions double as the model's
    output instructions, so the prompt body only needs to convey context and
    the rating-scale guidance.
    """

    rating: PortfolioRating = Field(
        description=(
            "最终仓位评级。必须是 买入 / 增持 / 持有 / 减持 / 卖出 之一，基于分析师的辩论得出。"
        ),
    )
    risk_level: RiskLevel = Field(
        description=(
            "评估出的交易风险等级。必须是 极高 / 高 / 中 / 低 / 极低 之一。"
        ),
    )
    max_position_size: str = Field(
        description=(
            "严格的建议最大持仓比例上限，例如 '不超过总仓位的 10%' 或 '建议空仓'。"
        ),
    )
    executive_summary: str = Field(
        description=(
            "简明扼要的执行计划，涵盖入场策略、仓位大小、关键风险位和时间跨度。两到四句话。"
        ),
    )
    investment_thesis: str = Field(
        description=(
            "锚定于分析师辩论中具体证据的详细理由。如果提示词上下文中引用了之前的教训，请将其纳入；否则仅依赖当前的分析。"
        ),
    )
    entry_price: Optional[float] = Field(
        default=None,
        description="建议的入场价，必须参考交易员的建议。",
    )
    stop_loss: Optional[float] = Field(
        default=None,
        description="建议的止损价，必须参考交易员的建议。",
    )
    price_target: Optional[float] = Field(
        default=None,
        description="以该标的报价币种计价的可选目标价。",
    )
    time_horizon: Optional[str] = Field(
        default=None,
        description="可选的建议持有期，例如 '3-6 个月'。",
    )


def render_pm_decision(decision: PortfolioDecision) -> str:
    """Render a PortfolioDecision back to the markdown shape the rest of the system expects.

    Memory log, CLI display, and saved report files all read this markdown,
    so the rendered output preserves the exact section headers (``**评级**``,
    ``**执行摘要**``, ``**投资逻辑**``) that downstream
    parsers and the report writers already handle.
    """
    parts = [
        f"**评级**: {decision.rating.value}",
        f"**风险等级**: {decision.risk_level.value}",
        f"**最大仓位建议**: {decision.max_position_size}",
        "",
        f"**执行摘要**: {decision.executive_summary}",
        "",
        f"**投资逻辑**: {decision.investment_thesis}",
    ]
    if decision.entry_price is not None:
        parts.extend(["", f"**入场价**: {decision.entry_price}"])
    if decision.stop_loss is not None:
        parts.extend(["", f"**止损价**: {decision.stop_loss}"])
    if decision.price_target is not None:
        parts.extend(["", f"**价格目标**: {decision.price_target}"])
    if decision.time_horizon:
        parts.extend(["", f"**时间跨度**: {decision.time_horizon}"])
    return "\n".join(parts)
