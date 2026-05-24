"""Launch the TradingAgents API service via `tradingagents-api` command."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    # Starts the FastAPI application using uvicorn server in reloading development mode
    print("🚀 Starting VibeInvesTradingAgents API Service on http://localhost:8000 ...")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "tradingagents.api.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--reload",
        ]
    )


if __name__ == "__main__":
    main()
