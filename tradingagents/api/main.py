"""FastAPI Main entrypoint for VibeInvesTradingAgents."""

from __future__ import annotations

import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from tradingagents.api.routes import router

app = FastAPI(
    title="VibeInvesTradingAgents API Service",
    description="A-share and Mutual Fund multi-agent research framework decoupled Web backend.",
    version="0.2.4",
)

# Configure CORS for seamless frontend-backend local communications
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits all local connections (Vite, Android WebView etc.)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include core Multi-Agent API Router
app.include_router(router)

# Optional SPA frontend static file hosting
# When front-end React SPA is built into web-spa/dist, FastAPI can host it directly.
SPA_DIST_DIR = Path(__file__).resolve().parent.parent.parent / "web-spa" / "dist"

if SPA_DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=SPA_DIST_DIR / "assets"), name="assets")

    @app.get("/{catchall:path}")
    def serve_spa(catchall: str):
        # Fallback to index.html for React Router routing to work smoothly
        index_file = SPA_DIST_DIR / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        return {"message": "SPA built directory exists, but index.html is missing."}
else:
    @app.get("/")
    def welcome():
        return {
            "status": "online",
            "message": "VibeInvesTradingAgents API is running in local decoupled mode. Build frontend to host it here.",
            "endpoints_docs": "/docs",
        }
