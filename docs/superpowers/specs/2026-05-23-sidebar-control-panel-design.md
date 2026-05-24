# Streamlit Sidebar Glassmorphic Control Panel Design Spec

**Date**: 2026-05-23
**Feature**: Sidebar Floating Control Console & Main Page Purification
**Status**: APPROVED

---

## 1. Goal

Improve the WebUI interactive layout by migrating task execution controls (Pause, Resume, Restart) from the bottom of the main page to the left sidebar. This decouples the research report viewer from process control, creating an immersive academic reading experience on the main page while placing thread lifecycle controls right at the user's fingertips inside the sidebar.

---

## 2. Design Specifications

### 2.1 Sidebar Decoupling & Auto-Collapse
- **Idle State**: Render input widgets (`analysis_type`, `input_ticker`, `input_date`, `selected_llm_name`) and action buttons (`⚡ 开始分析`, `⚙️ 模型配置`) as usual.
- **Active State (`tracker.is_running` is True)**:
  - Conditionally **hide** all idle-state input widgets. This cleans up clutter and avoids accidental mid-run parameter changes.
  - Dynamically slide in the **Glassmorphic Control Console**.

### 2.2 Glassmorphic Control Console
The control console card is styled using modern translucent frosted-glass styling to evoke a command-center aesthetic:
- **Card Background & Filter**: `background: rgba(255, 255, 255, 0.015); backdrop-filter: blur(20px);`
- **Border styling**: `border: 1px solid rgba(255, 90, 31, 0.15); border-radius: 12px;`
- **Status Dashboard Indicator**:
  - **Running State**: Pulsing amber circle (via CSS keyframe animation) showing `● ACTIVE RUNNING`.
  - **Paused State**: Static yellow/gray circle showing `● SYSTEM PAUSED`.
- **Mini-Metrics display**:
  - `TICKER / DATE`: Target under research.
  - `ELAPSED TIME`: Accurate session ticker (`MM:SS`).
  - `STAGES COMPLETED`: Progress ratio (e.g., `4/13`).
  - `LLM CALLS`: Real-time call aggregator.
- **Controls Action Bar**:
  - A layout of `st.columns([2, 1])` containing:
    - **Primary Button (2/3 width)**: Toggles between `⏸️ 暂停分析` (dark styled) and `▶️ 继续分析` (amber highlight).
    - **Secondary Button (1/3 width)**: Ghost styled `🔄 重新开始`. Instantly terminates current running handles, purges tracker caches, and sets `st.session_state["start_analysis"]` to trigger thread re-scaffolding.

### 2.3 Main Page Purification
- Completely **remove** the horizontal buttons layout and rerun loops block under `elif tracker and tracker.is_running:` in [web/app.py](file:///Users/darer/Downloads/TradingAgents-astock/web/app.py).
- The main page now solely displays the node progress layout during execution and the completed markdown text blocks after completion, restoring pure focus to the quantitative outputs.

---

## 3. Data Flow & Multi-threading Interactions

```mermaid
sequenceDiagram
    autonumber
    actor User as Client Browser
    participant UI as Streamlit UI thread
    participant ST as st.session_state
    participant Tracker as ProgressTracker
    participant Runner as Daemon Runner thread

    Note over User, UI: Analysis running...
    UI->>User: Renders Sidebar Console (Pulse indicator & stats)
    User->>UI: Clicks "⏸️ 暂停分析"
    UI->>Tracker: Calls tracker.pause() (Clears pause_event Event)
    UI->>UI: Triggers st.rerun()
    Note over UI, User: Rerender Sidebar -> Shows "SYSTEM PAUSED" & halts auto st.rerun()
    Runner->>Runner: Finishes current node node_lockup
    Runner->>Tracker: Calls wait_if_paused()
    Note over Runner, Tracker: Event is cleared! Thread sleeps at wait_if_paused()
    
    User->>UI: Clicks "▶️ 继续分析"
    UI->>Tracker: Calls tracker.resume() (Sets pause_event Event)
    UI->>UI: Triggers st.rerun() & resumes 2s auto-refresh
    Tracker-->>Runner: Signals Event! Wakes up thread
    Runner->>Runner: Continues next stage quality_gate...
```

---

## 4. End-to-End Testing & Verification Spec

To ensure robust operation across frontend and backend boundaries, the following **E2E verification sequence** must be conducted upon code deployment:

1. **Unit Verification**: Run Pytest offline to verify data and adapter soundness:
   ```bash
   pytest tests/test_macro_financial_analyst.py -v
   pytest tests/test_signal_processing.py -v
   ```
2. **E2E Startup**: Spin up Streamlit WebUI in bypassed network mode.
3. **Execution & Sidebar Collapse**: Trigger a stock run (e.g. `300033`). Check that the sidebar inputs instantly collapse, and the breathing glass card slides in with correct live statistics.
4. **Clean Boundary Pause**: Click `⏸️ 暂停分析`. Confirm that:
   - The UI timer pauses immediately.
   - Automatic 2-second Rerun page-blinking ceases.
   - In backend tasks, verify the runner thread sleeps gracefully at the current node border.
5. **Interactive Stage Clicking during Pause**: While paused, click different stage buttons (e.g. pending `多空辩论`, completed `基本面`, active `政策分析`). Confirm that the report card correctly adapts and previews corresponding methodology logics or report results respectively.
6. **Thread Wakeup**: Click `▶️ 继续分析`. Confirm that the progress bar resumes advancement and the UI starts updating again.
7. **E2E Reset & Clean State**: Click `🔄 重新开始` during active running. Check that the sidebar input controls slide back into view, the previous thread dies cleanly, and a brand-new run initiates on next render.
