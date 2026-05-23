"""Real-time progress display for the analysis pipeline."""

from __future__ import annotations

import textwrap

import streamlit as st

from web.progress import PIPELINE_STAGES, ProgressTracker


def _status_badge(status: str) -> str:
    if status == "done":
        return '<div style="width:10px; height:10px; background:#22c55e; border-radius:50%; display:inline-block; box-shadow: 0 0 8px #22c55e;"></div>'
    if status == "active":
        return '<div style="width:10px; height:10px; background:#ff5a1f; border-radius:50%; display:inline-block; box-shadow: 0 0 10px #ff5a1f; animation: pulse 1.5s infinite;"></div>'
    return '<div style="width:10px; height:10px; border:1px solid #333; border-radius:50%; display:inline-block;"></div>'


def _format_time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    return f"{m}:{s:02d}"


def render_progress(tracker: ProgressTracker) -> None:
    """Render the pipeline progress panel."""

    st.markdown(
        f"""<style>
@keyframes pulse {{
0% {{ transform: scale(1); opacity: 1; }}
50% {{ transform: scale(1.3); opacity: 0.7; }}
100% {{ transform: scale(1); opacity: 1; }}
}}
</style>
<div class="glass-panel animate-in" style="margin-bottom: 2rem;">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
<div>
<div style="font-family: 'Space Grotesk', sans-serif; font-size: 1.5rem; font-weight: 700; color: var(--text-main);">
分析引擎运行中 ({'个股' if tracker.analysis_type == 'stock' else '基金'})
</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; color: var(--primary); letter-spacing: 0.1em; margin-top: 0.2rem;">
TICKER: {tracker.ticker}
</div>
</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 1.2rem; font-weight: 700; color: #555;">
{_format_time(tracker.elapsed)}
</div>
</div>""",
        unsafe_allow_html=True,
    )

    stages = tracker.stages
    valid_stage_ids = {s["id"] for s in stages}
    completed = sum(1 for sid in tracker.completed_stages if sid in valid_stage_ids)
    total = len(stages)
    pct = completed / total if total else 0
    pct = min(1.0, max(0.0, pct))
    st.progress(pct)
    st.markdown(
        f"""<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; color: #555; text-align: right; margin-top: 0.5rem;">
PIPELINE STABILITY: OPTIMAL | {completed}/{total} STAGES COMPLETE
</div>""",
        unsafe_allow_html=True,
    )

    # Dynamically split stages: Analysts vs Synthesis
    if tracker.analysis_type == "fund":
        analyst_stages = stages[:3]
        post_stages = stages[3:]
    else:
        analyst_stages = stages[:7]
        post_stages = stages[7:]

    st.markdown(
        '<div style="margin: 2rem 0 1rem; font-family: \'JetBrains Mono\', monospace; font-size: 0.65rem; color: #444; letter-spacing: 0.2em; text-transform: uppercase;">Core Analyst Cluster</div>',
        unsafe_allow_html=True,
    )

    cols = st.columns(len(analyst_stages))
    for col, stage in zip(cols, analyst_stages):
        status = tracker.stage_status(stage["id"])
        badge = _status_badge(status)
        label_color = "#f5f1eb" if status == "active" else "#555" if status == "pending" else "#22c55e"
        col.markdown(
            f"""<div style="text-align:center; padding:0.8rem 0; background: rgba(255,255,255,0.01); border-radius: 8px;">
{badge}<br>
<div style="font-size:0.65rem; font-family: 'Space Grotesk', sans-serif; color:{label_color}; margin-top:0.8rem; text-transform:uppercase; letter-spacing:0.05em;">{stage['name']}</div>
</div>""",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div style="margin: 2rem 0 1rem; font-family: \'JetBrains Mono\', monospace; font-size: 0.65rem; color: #444; letter-spacing: 0.2em; text-transform: uppercase;">Synthesis & Validation</div>',
        unsafe_allow_html=True,
    )

    cols2 = st.columns(len(post_stages))
    for col, stage in zip(cols2, post_stages):
        status = tracker.stage_status(stage["id"])
        badge = _status_badge(status)
        label_color = "#f5f1eb" if status == "active" else "#555" if status == "pending" else "#22c55e"
        col.markdown(
            f"""<div style="text-align:center; padding:0.8rem 0; background: rgba(255,255,255,0.01); border-radius: 8px;">
{badge}<br>
<div style="font-size:0.65rem; font-family: 'Space Grotesk', sans-serif; color:{label_color}; margin-top:0.8rem; text-transform:uppercase; letter-spacing:0.05em;">{stage['name']}</div>
</div>""",
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("LLM CALLS", tracker.llm_calls)
    c2.metric("TOOL CALLS", tracker.tool_calls)
    c3.metric("TOKENS IN", f"{tracker.tokens_in:,}")
    c4.metric("TOKENS OUT", f"{tracker.tokens_out:,}")

    if tracker.error:
        st.error(f"错误: {tracker.error}")

    last_report = ""
    last_name = ""
    for stage in reversed(tracker.stages):
        if stage["id"] in tracker.stage_reports:
            last_report = tracker.stage_reports[stage["id"]]
            last_name = stage["name"]
            break

    if last_report:
        with st.expander(f"最新完成: {last_name}", expanded=False):
            st.markdown(last_report[:3000])
