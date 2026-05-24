"""FastAPI Router for TradingAgents Web Decoupling."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.api.manager import task_manager
from cli.llm_config import (
    load_providers,
    add_provider,
    delete_provider as cli_delete_provider,
    update_provider as cli_update_provider,
)

router = APIRouter(prefix="/api/v1")


class StartAnalysisRequest(BaseModel):
    ticker: str
    trade_date: str
    analysis_type: str = "stock"  # "stock" or "fund"
    llm_name: Optional[str] = None


class ProviderRequest(BaseModel):
    name: str
    provider_type: str
    base_url: Optional[str] = None
    api_key: str
    deep_think_llm: str
    quick_think_llm: str


def _build_config(llm_name: Optional[str] = None) -> dict:
    """Build the engine config dict based on system defaults and selected LLM."""
    config = DEFAULT_CONFIG.copy()
    selected_llm = None
    
    if llm_name:
        providers = load_providers()
        selected_llm = next((p for p in providers if p["name"] == llm_name), None)
        
    if selected_llm:
        config["llm_provider"] = selected_llm["provider_type"]
        config["deep_think_llm"] = selected_llm.get("deep_think_llm") or os.getenv("DEEP_THINK_LLM", "gpt-4o")
        config["quick_think_llm"] = selected_llm.get("quick_think_llm") or os.getenv("QUICK_THINK_LLM", "gpt-4o-mini")
        config["backend_url"] = selected_llm.get("base_url")
        config["api_key"] = selected_llm.get("api_key")
    else:
        config["llm_provider"] = os.getenv("LLM_PROVIDER", "minimax")
        config["deep_think_llm"] = os.getenv("DEEP_THINK_LLM", "MiniMax-M2.7")
        config["quick_think_llm"] = os.getenv("QUICK_THINK_LLM", "MiniMax-M2.7-highspeed")
        config["backend_url"] = os.getenv("BACKEND_URL", None)

    # Set base stock APIs to a_stock
    config["data_vendors"] = {
        "core_stock_apis": "a_stock",
        "technical_indicators": "a_stock",
        "fundamental_data": "a_stock",
        "news_data": "a_stock",
        "signal_data": "a_stock",
    }
    config["max_debate_rounds"] = int(os.getenv("MAX_DEBATE_ROUNDS", 1))
    config["max_risk_discuss_rounds"] = int(os.getenv("MAX_RISK_DISCUSS_ROUNDS", 1))
    config["output_language"] = os.getenv("OUTPUT_LANGUAGE", "Chinese")
    
    # Store results under ~/.tradingagents/logs/ so history can scan it
    config["results_dir"] = str(web_get_results_dir())
    return config


def web_get_results_dir():
    from pathlib import Path
    return Path.home() / ".tradingagents" / "logs"


# ─── Analysis Tasks Endpoints ───────────────────────────────────────────────

@router.post("/analysis/start")
def start_analysis(req: StartAnalysisRequest):
    """Start an asynchronous Multi-Agent analysis task in the background."""
    try:
        config = _build_config(req.llm_name)
        task_id = task_manager.start_task(
            ticker=req.ticker,
            trade_date=req.trade_date,
            config=config,
            analysis_type=req.analysis_type,
        )
        return {"status": "success", "task_id": task_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis/status/{task_id}")
def get_analysis_status(task_id: str):
    """Get the running status, progress stages, and stats of an analysis task."""
    status = task_manager.get_task_status(task_id)
    if not status:
        raise HTTPException(status_code=404, detail="Task not found")
    return status


@router.post("/analysis/pause/{task_id}")
def pause_analysis(task_id: str):
    """Pause a running agent graph process."""
    success = task_manager.pause_task(task_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot pause task. Task may not be running or is already paused.")
    return {"status": "success", "message": f"Task {task_id} paused"}


@router.post("/analysis/resume/{task_id}")
def resume_analysis(task_id: str):
    """Resume a paused agent graph process."""
    success = task_manager.resume_task(task_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot resume task. Task may not be running or is not paused.")
    return {"status": "success", "message": f"Task {task_id} resumed"}


# ─── History & Archives Endpoints ───────────────────────────────────────────

@router.get("/history")
def get_history():
    """Retrieve list of all historical投研 reports."""
    try:
        return task_manager.get_history()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/report")
def get_report(path: str = Query(..., description="Absolute path to the historical report JSON file")):
    """Load a specific saved report JSON by its absolute path."""
    try:
        if not os.path.exists(path):
            raise HTTPException(status_code=404, detail="Report file not found")
        data = task_manager.load_analysis_report(path)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── LLM Config & Providers Endpoints ──────────────────────────────────────────

@router.get("/config/providers")
def get_providers():
    """Load all configured LLM providers."""
    try:
        return load_providers()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config/providers")
def create_provider(req: ProviderRequest):
    """Add a new LLM provider config."""
    try:
        add_provider(
            name=req.name,
            provider_type=req.provider_type,
            base_url=req.base_url,
            api_key=req.api_key,
            deep_think_llm=req.deep_think_llm,
            quick_think_llm=req.quick_think_llm,
        )
        return {"status": "success", "message": "Provider added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/config/providers/{old_name}")
def update_provider_by_name(old_name: str, req: ProviderRequest):
    """Update an existing LLM provider."""
    try:
        cli_update_provider(
            old_name=old_name,
            name=req.name,
            provider_type=req.provider_type,
            base_url=req.base_url,
            api_key=req.api_key,
            deep_think_llm=req.deep_think_llm,
            quick_think_llm=req.quick_think_llm,
        )
        return {"status": "success", "message": "Provider updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/config/providers/{name}")
def delete_provider_by_name(name: str):
    """Delete a configured LLM provider."""
    try:
        cli_delete_provider(name)
        return {"status": "success", "message": "Provider deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
