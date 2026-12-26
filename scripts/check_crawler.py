import asyncio

from src.browser import BrowserManager
from src.crawler import WebCrawler
from src.exceptions import CrawlError


async def test_crawler():

    print("\n--- Website Navigation Check ---\n")

    urls = [
        "https://postman.com",
        "https://supabase.com",
        "https://vapi.ai"
    ]

    successful = 0
    failed = 0

    async with BrowserManager() as browser:

        crawler = WebCrawler(browser)

        for url in urls:

            print(f"\nTesting: {url}")

            try:

                result = await crawler.fetch_page(url)

                print("[PASS] Website fetched")
                print("Status:", result["status_code"])
                print("Title:", result["title"])
                print("Final URL:", result["final_url"])
                print("HTML length:", len(result["html"]))

                successful += 1

            except CrawlError as error:

                print(f"[FAIL] {error}")

                failed += 1

    print("\n--- Test Summary ---")
    print("Successful:", successful)
    print("Failed:", failed)

    print("\n--- Crawler Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_crawler())