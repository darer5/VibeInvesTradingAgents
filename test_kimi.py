import os
from dotenv import load_dotenv
from tradingagents.llm_clients.factory import create_llm_client

load_dotenv()

provider = os.getenv("LLM_PROVIDER")
model = os.getenv("DEEP_THINK_LLM")
base_url = os.getenv("BACKEND_URL")

print(f"Testing provider={provider}, model={model}, base_url={base_url}")

try:
    client = create_llm_client(provider, model, base_url)
    llm = client.get_llm()
    response = llm.invoke("Hello, who are you?")
    print("Response:", response)
except Exception as e:
    print("Error during test:", str(e))
