"""Background thread runner for TradingAgentsGraph pipeline."""

from __future__ import annotations

import os
import re
import threading
from typing import Any

from web.progress import PIPELINE_STAGES, ProgressTracker


_REPORT_KEY_TO_STAGE = {s["report_key"]: s["id"] for s in PIPELINE_STAGES}

_ANALYST_REPORT_KEYS = [
    "market_report", "sentiment_report", "news_report",
    "fundamentals_report", "policy_report", "hot_money_report", "lockup_report",
    "fund_manager_report", "fund_performance_report", "fund_portfolio_report",
]


def _strip_think_tags(text: str) -> str:
    """Remove <think>...</think> blocks from LLM output."""
    if not isinstance(text, str):
        return str(text)
    return re.sub(r"<think>.*?</think>\s*", "", text, flags=re.DOTALL).strip()


def _detect_completed_stages(
    chunk: dict[str, Any],
    tracker: ProgressTracker,
) -> None:
    """Check the streamed chunk for newly completed stages."""
    from web.progress import FUND_PIPELINE_STAGES, PIPELINE_STAGES
    stages = FUND_PIPELINE_STAGES if tracker.analysis_type == "fund" else PIPELINE_STAGES
    report_key_to_stage = {s["report_key"]: s["id"] for s in stages}

    for report_key in _ANALYST_REPORT_KEYS:
        if report_key not in report_key_to_stage:
            continue
        stage_id = report_key_to_stage[report_key]
        content = chunk.get(report_key, "")
        if content and tracker.stage_status(stage_id) != "done":
            tracker.mark_stage_done(stage_id, _strip_think_tags(str(content)))

    dqs = chunk.get("data_quality_summary", "")
    if dqs and tracker.stage_status("quality_gate") != "done":
        tracker.mark_stage_done("quality_gate", str(dqs))

    debate = chunk.get("investment_debate_state")
    if debate and (isinstance(debate, dict) or isinstance(debate, str)):
        # For fund graph, investment_debate_state might be a summary string directly or a dict
        if tracker.analysis_type == "fund":
            if isinstance(debate, str) and debate and tracker.stage_status("debate") != "done":
                tracker.mark_stage_done("debate", _strip_think_tags(debate))
            elif isinstance(debate, dict):
                history = debate.get("history", "")
                if history and tracker.stage_status("debate") != "done":
                    tracker.mark_stage_done("debate", _strip_think_tags(str(history)))
        else:
            if isinstance(debate, dict):
                judge = debate.get("judge_decision", "")
                if judge and tracker.stage_status("debate") != "done":
                    tracker.mark_stage_done("debate", str(judge))

    trader_plan = chunk.get("trader_investment_plan", "")
    if trader_plan and tracker.stage_status("trader") != "done":
        tracker.mark_stage_done("trader", _strip_think_tags(str(trader_plan)))

    risk = chunk.get("risk_debate_state")
    if risk and isinstance(risk, dict):
        risk_judge = risk.get("judge_decision", "")
        if risk_judge and tracker.stage_status("risk") != "done":
            tracker.mark_stage_done("risk", str(risk_judge))

    final = chunk.get("final_trade_decision", "")
    if final and tracker.stage_status("pm") != "done":
        tracker.mark_stage_done("pm", _strip_think_tags(str(final)))


def _infer_active_stage(tracker: ProgressTracker) -> None:
    """Set the current_stage to the first non-completed stage."""
    for sid in tracker.stage_ids:
        if tracker.stage_status(sid) == "pending":
            tracker.mark_stage_active(sid)
            return


def _run(ticker: str, trade_date: str, config: dict, tracker: ProgressTracker) -> None:
    """Execute the full pipeline in the current thread."""
    from cli.stats_handler import StatsCallbackHandler
    from tradingagents.graph.trading_graph import TradingAgentsGraph
    from tradingagents.graph.fund_graph import FundAgentsGraph

    stats = StatsCallbackHandler()

    if tracker.analysis_type == "fund":
        graph = FundAgentsGraph(
            debug=True,
            config=config,
            callbacks=[stats],
        )
    else:
        graph = TradingAgentsGraph(
            debug=True,
            config=config,
            callbacks=[stats],
        )

    if tracker.analysis_type == "fund":
        # FundAgentsGraph uses run() which handles everything
        # But we want streaming for progress updates
        # Let's adapt to stream like TradingAgentsGraph
        init_state = {
            "messages": [("human", f"请对基金 {ticker} 进行深度投研分析。")],
            "company_of_interest": ticker,
            "trade_date": trade_date,
            "analysis_type": "fund",
            "sender": "user",
            "investment_debate_state": {"count": 0, "history": ""},
            "market_report": "", "sentiment_report": "", "news_report": "", "fundamentals_report": "",
            "policy_report": "", "hot_money_report": "", "lockup_report": "",
            "fund_manager_report": "", "fund_performance_report": "", "fund_portfolio_report": ""
        }
        # For FundAgentsGraph, we need to compile with checkpointer if needed, 
        # but here we just use the compiled app
        app = graph.app 
        from tradingagents.graph.checkpointer import thread_id
        tid = thread_id(ticker, trade_date)
        graph_config = {"configurable": {"thread_id": tid}, "callbacks": [stats]}
        
        last_chunk: dict[str, Any] = {}
        for chunk in app.stream(init_state, config=graph_config, stream_mode="values"):
            tracker.wait_if_paused() # 注入安全拦截器
            last_chunk = chunk
            _detect_completed_stages(chunk, tracker)
            _infer_active_stage(tracker)
            s = stats.get_stats()
            tracker.update_stats(s["llm_calls"], s["tool_calls"], s["tokens_in"], s["tokens_out"])
            
        from web.history import extract_signal
        signal = extract_signal(last_chunk)
        if signal == "N/A":
            signal = "FUND"
    else:
        init_state = graph.propagator.create_initial_state(ticker, trade_date)
        args = graph.propagator.get_graph_args(callbacks=[stats])

        last_chunk = {}
        for chunk in graph.graph.stream(init_state, **args):
            tracker.wait_if_paused() # 注入安全拦截器
            last_chunk = chunk
            _detect_completed_stages(chunk, tracker)
            _infer_active_stage(tracker)

            s = stats.get_stats()
            tracker.update_stats(s["llm_calls"], s["tool_calls"], s["tokens_in"], s["tokens_out"])

        signal = graph.process_signal(last_chunk.get("final_trade_decision", ""))

    graph.ticker = ticker
    # Ensure results_dir exists
    os.makedirs(config.get("results_dir", "results"), exist_ok=True)
    
    # Adapt _log_state for FundAgentsGraph if needed, or just use a generic logger
    if hasattr(graph, "_log_state"):
        graph._log_state(trade_date, last_chunk)
    else:
        # Simple logging for fund
        import json
        from pathlib import Path
        log_dir = Path(config.get("results_dir", "results")) / ticker / trade_date
        log_dir.mkdir(parents=True, exist_ok=True)
        with open(log_dir / f"full_states_log_{trade_date}.json", "w", encoding="utf-8") as f:
            # Clean messages for JSON serialization
            log_chunk = last_chunk.copy()
            if "messages" in log_chunk:
                log_chunk["messages"] = [str(m) for m in log_chunk["messages"]]
            json.dump(log_chunk, f, ensure_ascii=False, indent=2)

    tracker.mark_complete(last_chunk, signal)


def run_analysis_in_thread(
    ticker: str,
    trade_date: str,
    config: dict,
    tracker: ProgressTracker,
) -> threading.Thread:
    """Launch the pipeline in a daemon thread. Returns the thread handle."""
    tracker.ticker = ticker
    tracker.trade_date = trade_date
    tracker.is_running = True
    tracker.mark_stage_active("market")

    def _target() -> None:
        try:
            _run(ticker, trade_date, config, tracker)
        except Exception as exc:
            tracker.mark_error(str(exc))

    t = threading.Thread(target=_target, daemon=True)
    t.start()
    return t
