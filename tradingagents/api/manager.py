"""Task manager for TradingAgents Web Decoupling.

Maintains running agent graphs in background threads and manages their trackers.
"""

from __future__ import annotations

import time
import uuid
from typing import Any, Dict, Optional, Tuple

from web.progress import ProgressTracker
from web.runner import run_analysis_in_thread
from web.history import get_history as web_get_history, load_analysis as web_load_analysis


class AnalysisTaskManager:
    """Thread-safe manager for orchestrating background TradingAgents tasks."""

    def __init__(self) -> None:
        # Maps task_id -> (ProgressTracker, Thread)
        self._tasks: Dict[str, Tuple[ProgressTracker, Any]] = {}

    def start_task(
        self,
        ticker: str,
        trade_date: str,
        config: dict,
        analysis_type: str = "stock",
        llm_name: Optional[str] = None,
    ) -> str:
        """Create and launch a background agent graph task."""
        task_id = f"task_{int(time.time())}_{ticker}_{uuid.uuid4().hex[:6]}"
        tracker = ProgressTracker(
            ticker=ticker,
            trade_date=trade_date,
            analysis_type=analysis_type,
        )
        
        # Override llm_name in run arguments if needed
        # We can construct the final config directly in the router and pass it here
        thread = run_analysis_in_thread(
            ticker=ticker,
            trade_date=trade_date,
            config=config,
            tracker=tracker,
        )
        
        self._tasks[task_id] = (tracker, thread)
        return task_id

    def get_task_status(self, task_id: str) -> Optional[dict]:
        """Get serializable status of a task by ID."""
        if task_id not in self._tasks:
            return None
        
        tracker, _ = self._tasks[task_id]
        
        # Calculate status for all stages
        stages_status = {}
        for stage in tracker.stages:
            sid = stage["id"]
            stages_status[sid] = {
                "name": stage["name"],
                "icon": stage["icon"],
                "status": tracker.stage_status(sid),
                "report": tracker.stage_reports.get(sid, ""),
            }

        return {
            "task_id": task_id,
            "ticker": tracker.ticker,
            "trade_date": tracker.trade_date,
            "analysis_type": tracker.analysis_type,
            "is_running": tracker.is_running,
            "is_complete": tracker.is_complete,
            "is_paused": tracker.is_paused,
            "error": tracker.error,
            "current_stage": tracker.current_stage,
            "completed_stages": list(tracker.completed_stages),
            "stats": {
                "llm_calls": tracker.llm_calls,
                "tool_calls": tracker.tool_calls,
                "tokens_in": tracker.tokens_in,
                "tokens_out": tracker.tokens_out,
            },
            "elapsed": round(tracker.elapsed, 1),
            "stages": stages_status,
            "signal": tracker.signal,
            "final_state": tracker.final_state if tracker.is_complete else {}
        }

    def pause_task(self, task_id: str) -> bool:
        """Pause a running task."""
        if task_id not in self._tasks:
            return False
        tracker, _ = self._tasks[task_id]
        if tracker.is_running and not tracker.is_paused:
            tracker.pause()
            return True
        return False

    def resume_task(self, task_id: str) -> bool:
        """Resume a paused task."""
        if task_id not in self._tasks:
            return False
        tracker, _ = self._tasks[task_id]
        if tracker.is_running and tracker.is_paused:
            tracker.resume()
            return True
        return False

    def get_history(self) -> list[dict[str, str]]:
        """Get all historical reports."""
        return web_get_history()

    def load_analysis_report(self, path: str) -> dict[str, Any]:
        """Load detailed state of a historical report."""
        return web_load_analysis(path)


# Global single-instance task manager
task_manager = AnalysisTaskManager()
