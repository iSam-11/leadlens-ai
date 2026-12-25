from src.config import settings

print("\n--- Configuration Check ---")

print("Groq API key configured:", bool(settings.groq_api_key))
print("Tavily API key configured:", bool(settings.tavily_api_key))

print("Maximum pages:", settings.max_pages_per_domain)
print("Maximum crawl depth:", settings.max_crawl_depth)
print("Page timeout:", settings.page_timeout)

print("\nConfiguration loaded successfully.")