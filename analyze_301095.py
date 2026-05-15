import os
from dotenv import load_dotenv
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# Load .env file
load_dotenv()

# Build config from environment variables
config = DEFAULT_CONFIG.copy()
config["llm_provider"] = os.getenv("LLM_PROVIDER", "anthropic")
config["deep_think_llm"] = os.getenv("DEEP_THINK_LLM", "kimi-for-coding")
config["quick_think_llm"] = os.getenv("QUICK_THINK_LLM", "kimi-for-coding")
config["backend_url"] = os.getenv("BACKEND_URL", "https://api.kimi.com/coding/")
config["output_language"] = os.getenv("OUTPUT_LANGUAGE", "Chinese")

print("--- Analysis Configuration ---")
for k in ["llm_provider", "deep_think_llm", "quick_think_llm", "backend_url", "output_language"]:
    print(f"{k}: {config[k]}")
print("------------------------------\n")

# Initialize the graph
ta = TradingAgentsGraph(debug=True, config=config)

# Run analysis for 301095 on today's date
ticker = "301095"
date = "2026-05-14"

print(f"Starting analysis for {ticker} on {date}...")
try:
    final_state, decision = ta.propagate(ticker, date)
    print("\n" + "="*50)
    print("FINAL DECISION:")
    print("="*50)
    print(decision)
except Exception as e:
    import traceback
    print(f"\nAnalysis FAILED: {e}")
    traceback.print_exc()
