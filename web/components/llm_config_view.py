"""LLM Configuration View: Manage providers and API keys with a glassmorphic UI."""

import streamlit as st
from cli.llm_config import load_providers, add_provider, delete_provider, update_provider

def render_llm_config_view():
    """Render the LLM configuration management page."""
    
    st.markdown(
        """<div class="animate-in" style="margin-bottom: 2rem;">
<div style="font-family: 'Space Grotesk', sans-serif; font-size: 2.5rem; font-weight: 700; letter-spacing: -0.02em;">
LLM <span style="color: var(--primary);">CONFIGURATION</span>
</div>
<div style="color: #666; font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; letter-spacing: 0.1em; text-transform: uppercase; margin-top: -0.5rem;">
MANAGE PROVIDERS & CREDENTIALS
</div>
</div>""",
        unsafe_allow_html=True,
    )

    providers = load_providers()
    
    # Selection state for editing
    if "editing_provider" not in st.session_state:
        st.session_state["editing_provider"] = None

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("### 已配置模型")
        
        if not providers:
            st.info("暂无配置，请在右侧添加。")
        
        for p in providers:
            is_editing = st.session_state["editing_provider"] == p["name"]
            border_color = "var(--primary)" if is_editing else "var(--glass-border)"
            glow = "0 0 15px var(--primary-glow)" if is_editing else "none"
            
            # Use columns to put a "Select" button inside a card-like area
            with st.container():
                st.markdown(
                    f"""<div class="glass-panel" style="border-color: {border_color}; box-shadow: {glow}; margin-bottom: 1rem; position: relative;">
<div style="font-weight: 700; color: { 'var(--primary)' if is_editing else 'var(--text-main)' }; font-size: 1.1rem; margin-bottom: 0.2rem;">{p['name']}</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; color: #888;">TYPE: {p['provider_type']}</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; color: #555; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">URL: {p['base_url'] or 'Default'}</div>
<div style="font-family: 'JetBrains Mono', monospace; font-size: 0.65rem; color: var(--primary); margin-top: 0.3rem;">DEEP: {p.get('deep_think_llm', 'N/A')} | QUICK: {p.get('quick_think_llm', 'N/A')}</div>
</div>""",
                    unsafe_allow_html=True,
                )
                
                # Invisible spacer to make room for the absolute overlay if we were using raw HTML, 
                # but in Streamlit we just put the button below.
                c1, c2, c3 = st.columns([3, 1, 1])
                with c2:
                    if st.button("编辑", key=f"edit_{p['name']}", use_container_width=True):
                        st.session_state["editing_provider"] = p["name"]
                        st.rerun()
                with c3:
                    if st.button("删除", key=f"del_{p['name']}", use_container_width=True):
                        delete_provider(p["name"])
                        if st.session_state["editing_provider"] == p["name"]:
                            st.session_state["editing_provider"] = None
                        st.rerun()

    with col2:
        editing_name = st.session_state["editing_provider"]
        is_new = editing_name is None
        
        st.markdown(f"### {'添加新模型' if is_new else '编辑模型'}")
        
        with st.form("provider_form", clear_on_submit=False):
            current = next((p for p in providers if p["name"] == editing_name), None) if editing_name else None
            
            name = st.text_input("显示名称 (Display Name)", value=current["name"] if current else "", placeholder="例: My Kimi")
            
            provider_type = st.selectbox(
                "服务商类型 (Provider Type)",
                options=["openai", "anthropic", "google", "xai", "deepseek", "qwen", "glm", "minimax", "azure", "ollama", "openrouter"],
                index=["openai", "anthropic", "google", "xai", "deepseek", "qwen", "glm", "minimax", "azure", "ollama", "openrouter"].index(current["provider_type"] if current else "openai")
            )
            
            base_url = st.text_input("API 端点 (Base URL)", value=str(current["base_url"]) if current and current["base_url"] else "", placeholder="例: https://api.openai.com/v1")
            
            api_key = st.text_input("API 密钥 (API Key)", type="password", value=current["api_key"] if current else "", placeholder="输入你的 API Key")

            d_col1, d_col2 = st.columns(2)
            with d_col1:
                deep_think = st.text_input("深度思考模型 (Deep Model)", value=current.get("deep_think_llm", "") if current else "", placeholder="例: gpt-4o")
            with d_col2:
                quick_think = st.text_input("快速思考模型 (Quick Model)", value=current.get("quick_think_llm", "") if current else "", placeholder="例: gpt-4o-mini")
            
            st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
            
            f_col1, f_col2 = st.columns(2)
            with f_col1:
                submitted = st.form_submit_state = st.form_submit_button("保存配置", use_container_width=True, type="primary")
            with f_col2:
                if st.form_submit_button("取消", use_container_width=True):
                    st.session_state["editing_provider"] = None
                    st.rerun()

            if submitted:
                if not name:
                    st.error("请输入显示名称")
                else:
                    url_val = base_url.strip() if base_url.strip() else None
                    if is_new:
                        # Check if name already exists
                        if any(p["name"] == name for p in providers):
                            st.error("该名称已存在")
                        else:
                            add_provider(name, provider_type, url_val, api_key, deep_think, quick_think)
                            st.success(f"已添加 {name}")
                            st.session_state["editing_provider"] = None
                            st.rerun()
                    else:
                        update_provider(editing_name, name, provider_type, url_val, api_key, deep_think, quick_think)
                        st.success(f"已更新 {name}")
                        st.session_state["editing_provider"] = None
                        st.rerun()

    st.markdown("<div style='margin-top: 4rem;'></div>", unsafe_allow_html=True)
    if st.button("← 返回主界面", use_container_width=False):
        st.session_state["show_llm_config"] = False
        st.rerun()
