import sys
import os

# Add project root to sys.path
sys.path.append(os.getcwd())

from cli.llm_config import load_providers
from tradingagents.llm_clients.model_catalog import get_known_models

def test_config():
    print("Testing LLM Providers Configuration...")
    providers = load_providers()
    gpt_agent = next((p for p in providers if p["name"] == "GPT-Agent (Claude)"), None)
    
    if gpt_agent:
        print(f"SUCCESS: Found provider '{gpt_agent['name']}'")
        print(f"  Type: {gpt_agent['provider_type']}")
        print(f"  URL: {gpt_agent['base_url']}")
        print(f"  Key: {gpt_agent['api_key'][:10]}...")
    else:
        # If not found in load_providers, check DEFAULT_PROVIDERS directly
        from cli.llm_config import DEFAULT_PROVIDERS
        gpt_agent_default = next((p for p in DEFAULT_PROVIDERS if p["name"] == "GPT-Agent (Claude)"), None)
        if gpt_agent_default:
            print("INFO: Provider found in DEFAULT_PROVIDERS but not in local config file.")
            print("      This is expected if ~/.tradingagents/llm_config.json already exists.")
        else:
            print("FAILURE: Provider 'GPT-Agent (Claude)' not found in DEFAULT_PROVIDERS.")

    print("\nTesting Model Catalog...")
    known_models = get_known_models()
    openai_models = known_models.get("openai", [])
    if "claude-sonnet-4-6" in openai_models:
        print("SUCCESS: 'claude-sonnet-4-6' added to OpenAI model catalog.")
    else:
        print("FAILURE: 'claude-sonnet-4-6' missing from OpenAI model catalog.")

if __name__ == "__main__":
    test_config()
