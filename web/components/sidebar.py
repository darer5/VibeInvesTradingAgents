"""Sidebar: stock input, config display, and history list."""

from __future__ import annotations

import textwrap
from datetime import date

import streamlit as st

from web.history import get_history


def render_sidebar() -> None:
    """Render the sidebar with input controls or active glassmorphic console."""
    import time
    
    st.markdown(
        """<div style="text-align:left; padding: 0.5rem 0 1.2rem;">
<div style="
font-family: 'Space Grotesk', sans-serif;
font-size: 1.8rem;
font-weight: 800;
background: linear-gradient(135deg, #ffffff 30%, #ff5a1f 100%);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
letter-spacing: -0.04em;
line-height: 1.1;
">
VibeInves <span style="font-weight: 400; font-size: 1.3rem; background: linear-gradient(135deg, #ff5a1f 0%, #ff8c42 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Quant</span>
</div>
<div style="
font-family: 'JetBrains Mono', monospace;
font-size: 0.65rem;
color: #4b5563;
letter-spacing: 0.25em;
margin-top: 0.5rem;
text-transform: uppercase;
">
Autonomous Agentic Quant
</div>
<div style="
margin-top: 1rem;
font-size: 0.7rem;
color: #374151;
">
by <a href="https://github.com/darer5" style="color: #4b5563; text-decoration:none; border-bottom: 1px solid #1f2937;">darer5</a>
</div>
</div>""",
        unsafe_allow_html=True,
    )

    st.markdown("---")
    
    # Check if a task is currently active
    tracker = st.session_state.get("tracker")
    is_busy = tracker is not None and tracker.is_running

    if is_busy and tracker:
        # ── RENDER HIGH-FIDELITY GLASSMORPHIC CONSOLE (Requirement 2) ────────────
        status = "paused" if tracker.is_paused else "running"
        pulse_color = "#fbbf24" if tracker.is_paused else "#FF6B00"
        pulse_shadow = "0 0 10px #fbbf24" if tracker.is_paused else "0 0 15px #FF6B00"
        label_text = "● SYSTEM PAUSED" if tracker.is_paused else "● ACTIVE RUNNING"
        
        # 1. Render Static CSS styles (No f-prefix, single braces, 100% crash-proof)
        st.markdown(
            """<style>
            @keyframes pulse_glow {
                0% { opacity: 0.4; transform: scale(0.95); }
                50% { opacity: 1; transform: scale(1.1); }
                100% { opacity: 0.4; transform: scale(0.95); }
            }
            .console-pulse {
                width: 9px;
                height: 9px;
                border-radius: 50%;
                display: inline-block;
                margin-right: 8px;
                animation: pulse_glow 1.8s infinite ease-in-out;
            }
            .glass-console {
                background: rgba(18, 20, 29, 0.72) !important;
                backdrop-filter: blur(24px) !important;
                -webkit-backdrop-filter: blur(24px) !important;
                border: 1px solid rgba(255, 107, 0, 0.22) !important;
                border-radius: 16px !important;
                padding: 1.4rem !important;
                margin-bottom: 1.2rem !important;
                box-shadow: 0 15px 35px rgba(0, 0, 0, 0.8), 0 0 15px rgba(255, 107, 0, 0.05), inset 0 1px 1px rgba(255, 255, 255, 0.05) !important;
            }
            </style>""",
            unsafe_allow_html=True,
        )
        
        # 2. Render Dynamic HTML dashboard (Dynamic colors injected via inline-style, 100% stable)
        st.markdown(
            f"""<div class="glass-console">
                <div style="display: flex; align-items: center; font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 700; color: {pulse_color}; margin-bottom: 1.2rem;">
                    <span class="console-pulse" style="background-color: {pulse_color}; box-shadow: {pulse_shadow};"></span> {label_text}
                </div>
                <div style="font-family: 'Space Grotesk', sans-serif; font-size: 0.82rem; color: #f5f1eb; font-weight: 500; margin-bottom: 0.6rem;">
                    🎯 标的: <span style="color:#fff; font-weight:700;">{tracker.ticker}</span>
                </div>
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: #888; line-height: 1.6;">
                    ⏱️ 累计耗时: <span style="color:#eee;">{int(tracker.elapsed // 60):02d}:{int(tracker.elapsed % 60):02d}</span><br>
                    📊 运行进度: <span style="color:#eee;">{len(tracker.completed_stages)}/13 STAGES</span><br>
                    🤖 LLM 交互: <span style="color:#eee;">{tracker.llm_calls} CALLS</span><br>
                    ⚙️ 工具调用: <span style="color:#eee;">{tracker.tool_calls} CALLS</span>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )
        
        # Action columns inside the sidebar
        c_p1, c_p2 = st.columns([2, 1])
        with c_p1:
            if tracker.is_paused:
                if st.button("▶️ 继续分析", key="side_resume", use_container_width=True):
                    tracker.resume()
                    st.rerun()
            else:
                if st.button("⏸️ 暂停分析", key="side_pause", use_container_width=True):
                    tracker.pause()
                    st.rerun()
        with c_p2:
            if st.button("🔄 重来", key="side_restart", use_container_width=True, help="放弃当前分析并重置"):
                # Clean up and push request parameters back into start queue
                st.session_state["start_analysis"] = {
                    "ticker": tracker.ticker,
                    "trade_date": tracker.trade_date,
                    "analysis_type": tracker.analysis_type,
                    "llm_name": st.session_state.get("selected_llm_name"),
                }
                st.session_state.pop("tracker", None)
                st.rerun()
                
    else:
        # ── RENDER STANDARD IDLE INPUTS ──────────────────────────────────────────
        st.markdown("#### 新建分析")

        analysis_type_label = st.radio(
            "分析类型",
            ["个股分析", "基金投研"],
            index=0,
            horizontal=True,
            key="analysis_type_selector"
        )
        analysis_type = "stock" if analysis_type_label == "个股分析" else "fund"

        ticker_label = "股票代码" if analysis_type == "stock" else "基金代码"
        ticker_placeholder = "例: 300750" if analysis_type == "stock" else "例: 000001"
        ticker_help = "输入6位A股代码" if analysis_type == "stock" else "输入6位基金代码"

        ticker = st.text_input(
            ticker_label,
            placeholder=ticker_placeholder,
            key="input_ticker",
            help=ticker_help,
        )

        c_in1, c_in2 = st.columns(2)
        with c_in1:
            trade_date = st.date_input(
                "分析日期",
                value=date.today(),
                key="input_date",
            )
        with c_in2:
            from cli.llm_config import load_providers
            providers = load_providers()
            provider_names = [p["name"] for p in providers]

            selected_llm_name = st.selectbox(
                "选择模型",
                options=provider_names,
                key="selected_llm_name",
                help="在'模型配置'中添加更多模型"
            )

        st.session_state["selected_llm"] = next((p for p in providers if p["name"] == selected_llm_name), providers[0] if providers else None)

        if st.button(
            "开始分析",
            use_container_width=True,
            disabled=not ticker,
            type="primary",
            key="btn_start_analysis",
        ):
            st.session_state["start_analysis"] = {
                "ticker": ticker.strip(),
                "trade_date": trade_date.strftime("%Y-%m-%d"),
                "llm_name": selected_llm_name,
                "analysis_type": analysis_type,
            }
            st.session_state["viewing_history"] = None
            st.session_state["show_llm_config"] = False
            st.rerun()

        st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)

        if st.button("⚙️ 模型配置", use_container_width=True, key="btn_model_config"):
            st.session_state["show_llm_config"] = True
            st.session_state["viewing_history"] = None
            st.session_state["tracker"] = None
            st.rerun()

    st.markdown("---")
    st.caption("⚠️ 仅供学习研究，不构成投资建议")
