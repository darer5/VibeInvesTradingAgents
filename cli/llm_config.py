import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any

# Home directory for TradingAgents configuration
TRADINGAGENTS_HOME = Path.home() / ".tradingagents"
CONFIG_FILE = TRADINGAGENTS_HOME / "llm_config.json"

DEFAULT_PROVIDERS = [
    {
        "name": "OpenAI",
        "provider_type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "",
        "deep_think_llm": "gpt-4o",
        "quick_think_llm": "gpt-4o-mini"
    },
    {
        "name": "Kimi (Moonshot)",
        "provider_type": "anthropic",
        "base_url": "https://api.kimi.com/coding/",
        "api_key": "",
        "deep_think_llm": "claude-3-5-sonnet-20240620",
        "quick_think_llm": "claude-3-5-sonnet-20240620"
    },
    {
        "name": "Google Gemini",
        "provider_type": "google",
        "base_url": None,
        "api_key": "",
        "deep_think_llm": "gemini-1.5-pro",
        "quick_think_llm": "gemini-1.5-flash"
    },
    {
        "name": "DeepSeek",
        "provider_type": "deepseek",
        "base_url": "https://api.deepseek.com",
        "api_key": "",
        "deep_think_llm": "deepseek-reasoner",
        "quick_think_llm": "deepseek-chat"
    },
    {
        "name": "MiniMax",
        "provider_type": "minimax",
        "base_url": "https://api.minimax.chat/v1",
        "api_key": "",
        "deep_think_llm": "abab6.5s-chat",
        "quick_think_llm": "abab6.5s-chat"
    },
    {
        "name": "xAI (Grok)",
        "provider_type": "xai",
        "base_url": "https://api.x.ai/v1",
        "api_key": "",
        "deep_think_llm": "grok-2-1212",
        "quick_think_llm": "grok-2-1212"
    },
    {
        "name": "Qwen (DashScope)",
        "provider_type": "qwen",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "api_key": "",
        "deep_think_llm": "qwen-max",
        "quick_think_llm": "qwen-plus"
    },
    {
        "name": "GPT-Agent (Claude)",
        "provider_type": "openai",
        "base_url": "https://gpt-agent.cc/v1",
        "api_key": "sk-9nS0Z3o1cnZHFjTBfs6WiaxricK4UCX4SGpuiNjANoAO84nq",
        "deep_think_llm": "claude-sonnet-4-6",
        "quick_think_llm": "claude-sonnet-4-6"
    }
]

def load_providers() -> List[Dict[str, Any]]:
    """Load LLM providers from the configuration file."""
    if not CONFIG_FILE.exists():
        save_providers(DEFAULT_PROVIDERS)
        return DEFAULT_PROVIDERS
    
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return DEFAULT_PROVIDERS

def save_providers(providers: List[Dict[str, Any]]) -> None:
    """Save LLM providers to the configuration file."""
    TRADINGAGENTS_HOME.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(providers, f, indent=4, ensure_ascii=False)

def add_provider(name: str, provider_type: str, base_url: Optional[str], api_key: str, deep_think_llm: str, quick_think_llm: str) -> None:
    """Add a new LLM provider."""
    providers = load_providers()
    providers.append({
        "name": name,
        "provider_type": provider_type,
        "base_url": base_url,
        "api_key": api_key,
        "deep_think_llm": deep_think_llm,
        "quick_think_llm": quick_think_llm
    })
    save_providers(providers)

def delete_provider(name: str) -> None:
    """Delete an LLM provider by name."""
    providers = load_providers()
    providers = [p for p in providers if p["name"] != name]
    save_providers(providers)

def update_provider(old_name: str, name: str, provider_type: str, base_url: Optional[str], api_key: str, deep_think_llm: str, quick_think_llm: str) -> None:
    """Update an existing LLM provider."""
    providers = load_providers()
    for p in providers:
        if p["name"] == old_name:
            p["name"] = name
            p["provider_type"] = provider_type
            p["base_url"] = base_url
            p["deep_think_llm"] = deep_think_llm
            p["quick_think_llm"] = quick_think_llm
            if api_key: # Only update if a new key is provided
                p["api_key"] = api_key
            break
    save_providers(providers)
