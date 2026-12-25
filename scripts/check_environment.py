import sys
import os
import importlib
from pathlib import Path
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

print("\n--- LeadLens AI Environment Check ---\n")

print(f"Python version: {sys.version.split()[0]}")

packages = [
    "playwright",
    "bs4",
    "trafilatura",
    "pydantic",
    "pydantic_settings",
    "groq",
    "tavily",
    "dotenv",
    "tenacity",
    "rich",
    "pytest",
    "pytest_asyncio",
]

print("\n1. Dependency Check")

for package in packages:
    try:
        importlib.import_module(package)
        print(f"[PASS] {package}")
    except ImportError:
        print(f"[FAIL] {package}")

print("\n2. API Configuration Check")

for key in ["GROQ_API_KEY", "TAVILY_API_KEY"]:
    if os.getenv(key, "").strip():
        print(f"[PASS] {key} configured")
    else:
        print(f"[MISSING] {key}")

print("\n3. Browser Check")

try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content("<title>LeadLens AI</title>")
        print(f"[PASS] Chromium launched: {page.title()}")
        browser.close()
except Exception as error:
    print(f"[FAIL] Browser: {error}")

print("\n--- Environment Check Complete ---")