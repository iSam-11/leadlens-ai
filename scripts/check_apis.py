import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

print("\n--- API Connectivity Check ---\n")

# Groq connectivity
try:
    groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])
    models = groq_client.models.list()

    print("[PASS] Groq API connected")
    print("\nAvailable Groq models:")

    for model in sorted(models.data, key=lambda m: m.id):
        print(f" - {model.id}")

except Exception as error:
    print(f"[FAIL] Groq: {type(error).__name__}: {error}")


# Tavily connectivity
try:
    tavily_client = TavilyClient(
        api_key=os.environ["TAVILY_API_KEY"]
    )

    response = tavily_client.search(
        query="Python programming language",
        search_depth="basic",
        max_results=1
    )

    print("\n[PASS] Tavily API connected")
    print(f"Results received: {len(response['results'])}")

except Exception as error:
    print(f"[FAIL] Tavily: {type(error).__name__}: {error}")

print("\n--- API Check Complete ---")