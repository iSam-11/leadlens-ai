import asyncio

from src.browser import BrowserManager
from src.crawler import WebCrawler
from src.crawl_manager import CrawlManager
from src.config import settings


async def test_crawl_manager():

    print("\n--- Autonomous Crawling Check ---\n")

    async with BrowserManager() as browser:

        crawler = WebCrawler(browser)

        manager = CrawlManager(crawler)

        result = await manager.crawl_domain(
            "supabase.com"
        )

        print("\n--- Crawl Summary ---")

        print("Domain:", result["domain"])

        print(
            "Attempted pages:",
            result["attempted_pages"]
        )

        print(
            "Successful pages:",
            result["successful_pages"]
        )

        print(
            "Errors:",
            len(result["errors"])
        )

        assert (
            result["attempted_pages"]
            <= settings.max_pages_per_domain
        )

        print("\n[PASS] Page limit respected")

        assert result["pages"], "No pages retrieved"

        print("[PASS] Website pages retrieved")

        for page in result["pages"]:

            assert (
                page["depth"]
                <= settings.max_crawl_depth
            )

        print("[PASS] Crawl depth respected")

        print("\n--- Retrieved Pages ---")

        for page in result["pages"]:

            print(
                f"Depth: {page['depth']} | "
                f"Priority: {page['priority_score']} | "
                f"{page['final_url']}"
            )

        if result["errors"]:

            print("\n--- Crawl Errors ---")

            for error in result["errors"]:

                print(
                    error["url"],
                    "|",
                    error["error"]
                )

    print("\n--- Crawl Manager Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_crawl_manager())