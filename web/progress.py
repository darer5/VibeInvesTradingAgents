"""Thread-safe progress tracker shared between the background runner and Streamlit UI."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from typing import Any, Optional


PIPELINE_STAGES: list[dict[str, str]] = [
    {"id": "market", "name": "技术分析", "icon": "📊", "report_key": "market_report"},
    {"id": "social", "name": "情绪分析", "icon": "💬", "report_key": "sentiment_report"},
    {"id": "news", "name": "新闻舆情", "icon": "📰", "report_key": "news_report"},
    {"id": "fundamentals", "name": "基本面", "icon": "📋", "report_key": "fundamentals_report"},
    {"id": "policy", "name": "政策分析", "icon": "🏛️", "report_key": "policy_report"},
    {"id": "macro_financial", "name": "宏观流动性", "icon": "🌐", "report_key": "macro_financial_report"},
    {"id": "hot_money", "name": "游资追踪", "icon": "🔥", "report_key": "hot_money_report"},
    {"id": "lockup", "name": "解禁监控", "icon": "🔒", "report_key": "lockup_report"},
    {"id": "quality_gate", "name": "质量门控", "icon": "✅", "report_key": "data_quality_summary"},
    {"id": "debate", "name": "多空辩论", "icon": "⚔️", "report_key": "investment_plan"},
    {"id": "trader", "name": "交易决策", "icon": "💹", "report_key": "trader_investment_plan"},
    {"id": "risk", "name": "风控评估", "icon": "🛡️", "report_key": "risk_debate_state"},
    {"id": "pm", "name": "最终决策", "icon": "👔", "report_key": "final_trade_decision"},
]

FUND_PIPELINE_STAGES: list[dict[str, str]] = [
    {"id": "fund_manager", "name": "基金经理", "icon": "👨‍💼", "report_key": "fund_manager_report"},
    {"id": "fund_performance", "name": "业绩表现", "icon": "📈", "report_key": "fund_performance_report"},
    {"id": "fund_portfolio", "name": "持仓穿透", "icon": "🔍", "report_key": "fund_portfolio_report"},
    {"id": "quality_gate", "name": "质量门控", "icon": "✅", "report_key": "data_quality_summary"},
    {"id": "debate", "name": "多空辩论", "icon": "⚔️", "report_key": "investment_debate_state"},
    {"id": "pm", "name": "最终决策", "icon": "👔", "report_key": "final_trade_decision"},
]

STAGE_IDS = [s["id"] for s in PIPELINE_STAGES]
FUND_STAGE_IDS = [s["id"] for s in FUND_PIPELINE_STAGES]


@dataclass
class ProgressTracker:
    """Mutable state container updated by the runner thread, read by the UI."""

    ticker: str = ""
    trade_date: str = ""
    analysis_type: str = "stock"  # "stock" or "fund"
    start_time: float = field(default_factory=time.time)

    is_running: bool = False
    is_complete: bool = False
    error: Optional[str] = None

    current_stage: str = ""
    completed_stages: list[str] = field(default_factory=list)
    stage_reports: dict[str, str] = field(default_factory=dict)

    final_state: dict[str, Any] = field(default_factory=dict)
    signal: str = ""

    llm_calls: int = 0
    tool_calls: int = 0
    tokens_in: int = 0
    tokens_out: int = 0

    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)
    pause_event: threading.Event = field(default_factory=threading.Event, repr=False)

    def __post_init__(self) -> None:
        # threading.Event is set by default (allows execution to proceed)
        self.pause_event.set()

    @property
    def is_paused(self) -> bool:
        return not self.pause_event.is_set()

    def pause(self) -> None:
        self.pause_event.clear()

    def resume(self) -> None:
        self.pause_event.set()

    def wait_if_paused(self) -> None:
        self.pause_event.wait()

    @property
    def stages(self) -> list[dict[str, str]]:
        return FUND_PIPELINE_STAGES if self.analysis_type == "fund" else PIPELINE_STAGES

    @property
    def stage_ids(self) -> list[str]:
        return FUND_STAGE_IDS if self.analysis_type == "fund" else STAGE_IDS

    def mark_stage_active(self, stage_id: str) -> None:
        with self._lock:
            self.current_stage = stage_id

    def mark_stage_done(self, stage_id: str, report: str = "") -> None:
        with self._lock:
            if stage_id in self.stage_ids:
                if stage_id not in self.completed_stages:
                    self.completed_stages.append(stage_id)
                if report:
                    self.stage_reports[stage_id] = report
            self.current_stage = ""

    def mark_complete(self, final_state: dict, signal: str) -> None:
        with self._lock:
            self.final_state = final_state
            self.signal = signal
            self.is_running = False
            self.is_complete = True

    def mark_error(self, err: str) -> None:
        with self._lock:
            self.error = err
            self.is_running = False

    def update_stats(self, llm: int, tool: int, tok_in: int, tok_out: int) -> None:
        with self._lock:
            self.llm_calls = llm
            self.tool_calls = tool
            self.tokens_in = tok_in
            self.tokens_out = tok_out

    @property
    def elapsed(self) -> float:
        return time.time() - self.start_time

    def stage_status(self, stage_id: str) -> str:
        with self._lock:
            if stage_id in self.completed_stages:
                return "done"
            if stage_id == self.current_stage:
                return "active"
            return "pending"
