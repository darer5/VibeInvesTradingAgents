# Dependency Refactoring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Clean up 7 redundant top-level dependencies from pyproject.toml, remove physical log leftovers, synchronize virtual environment, and run test verification.

**Architecture:** A three-phase implementation approach where each task represents a clean semantic change:
1. Declarative cleanup by updating the project's dependency spec file.
2. Physical tree cleanup by purging accidental junk logs.
3. Local development sandbox alignment via pip sync and pytest validation suite.

**Tech Stack:** Python 3.10+, pip (venv), setuptools (pyproject.toml), pytest

---

### Task 1: Project Configuration Refactoring (Modify `pyproject.toml`)

**Files:**
- Modify: `pyproject.toml:15-42`

- [ ] **Step 1: Modify dependencies in pyproject.toml**

  Modify `pyproject.toml` to remove the 7 redundant dependencies (`backtrader`, `langchain-experimental`, `parsel`, `pytz`, `redis`, `setuptools` from dependencies list, and `tqdm`). Ensure the version constraint lines are safely excised.

  The block under `dependencies` should be updated exactly as follows:
  ```toml
  dependencies = [
      "langchain-core>=0.3.81",
      "langchain-anthropic>=0.3.15",
      "langchain-google-genai>=4.0.0",
      "langchain-openai>=0.3.23",
      "langgraph>=0.4.8",
      "langgraph-checkpoint-sqlite>=2.0.0",
      "pandas>=2.3.0",
      "questionary>=2.1.0",
      "requests>=2.32.4",
      "rich>=14.0.0",
      "typer>=0.21.0",
      "stockstats>=0.6.5",
      "typing-extensions>=4.14.0",
      "yfinance>=0.2.63",
      "streamlit>=1.45.0",
      "fpdf2>=2.8.0",
      "python-dotenv>=1.1.0",
      "xalpha>=0.10.1",
  ]
  ```

- [ ] **Step 2: Commit configuration changes**

  Run:
  ```bash
  git add pyproject.toml
  git commit -m "chore: remove 7 redundant runtime dependencies from pyproject.toml"
  ```

---

### Task 2: Physical Cleanup (Delete Trash Files)

**Files:**
- Delete: `=2.0.0`
- Delete: `=4.14.0`

- [ ] **Step 1: Verify the presence of trash files**

  Run:
  ```bash
  ls -la =2.0.0 =4.14.0
  ```
  Expected output: Details of two files displaying their sizes and permissions.

- [ ] **Step 2: Remove the trash files**

  Run:
  ```bash
  rm =2.0.0 =4.14.0
  ```

- [ ] **Step 3: Commit the deletion**

  Run:
  ```bash
  git add =2.0.0 =4.14.0 2>/dev/null || true
  git commit -a -m "chore: remove accidental trash installation logs from root directory"
  ```

---

### Task 3: Local Environment Synchronization and Verification

**Files:**
- Modify: `.venv/` (Local Virtual Environment state)
- Test: All pytest suite modules under `tests/`

- [ ] **Step 1: Force uninstall the redundant dependencies in the local venv**

  Run:
  ```bash
  .venv/bin/pip uninstall -y backtrader langchain-experimental parsel redis tqdm
  ```
  Expected: Success logs indicating the removal of specified libraries.

- [ ] **Step 2: Re-run pip editable install to align dependencies and verify setup**

  Run:
  ```bash
  .venv/bin/pip install -e .
  ```
  Expected: Successful package metadata registration, verifying setup is intact.

- [ ] **Step 3: Run full pytest test suite to verify no regressions or imports failures**

  Run:
  ```bash
  .venv/bin/pytest
  ```
  Expected: All tests pass. No `ImportError` or `ModuleNotFoundError` is thrown.
