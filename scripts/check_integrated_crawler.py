import asyncio
import json
import time

from pathlib import Path

from src.browser import BrowserManager
from src.crawler import WebCrawler
from src.crawl_manager import CrawlManager
from src.config import settings
from src.exceptions import CrawlError


DOMAINS = [
    "postman.com",
    "supabase.com",
    "vapi.ai"
]


async def test_integrated_crawler():

    print("\n--- Integrated Crawler Check ---\n")

    start_time = time.perf_counter()

    reports = []

    async with BrowserManager() as browser:

        crawler = WebCrawler(browser)

        manager = CrawlManager(crawler)

        for domain in DOMAINS:

            print("\n" + "=" * 60)
            print("CRAWLING:", domain)
            print("=" * 60)

            domain_start = time.perf_counter()

            try:

                result = await manager.crawl_domain(domain)

                assert (
                    result["attempted_pages"]
                    <= settings.max_pages_per_domain
                )

                assert (
                    result["successful_pages"]
                    == len(result["pages"])
                )

                for page in result["pages"]:

                    assert (
                        page["depth"]
                        <= settings.max_crawl_depth
                    )

                    assert page["visible_text"].strip()

                    assert page["html"].strip()

                elapsed = round(
                    time.perf_counter() - domain_start,
                    2
                )

                report = {
                    "domain": domain,
                    "attempted_pages": result["attempted_pages"],
                    "successful_pages": result["successful_pages"],
                    "failed_pages": len(result["errors"]),
                    "execution_seconds": elapsed,
                    "status": (
                        "SUCCESS"
                        if result["pages"] and not result["errors"]
                        else "PARTIAL"
                        if result["pages"]
                        else "FAILED"
                    ),
                    "pages": [],
                    "errors": result["errors"]
                }

                for page in result["pages"]:

                    report["pages"].append({
                        "url": page["final_url"],
                        "title": page["title"],
                        "depth": page["depth"],
                        "priority": page["priority_score"],
                        "html_length": len(page["html"]),
                        "text_length": len(page["visible_text"])
                    })

                reports.append(report)

                print("\nStatus:", report["status"])
                print("Attempted:", report["attempted_pages"])
                print("Successful:", report["successful_pages"])
                print("Failed:", report["failed_pages"])
                print("Execution time:", elapsed, "seconds")

                print("\nRetrieved pages:")

                for page in report["pages"]:

                    print(
                        f"Depth: {page['depth']} | "
                        f"Priority: {page['priority']} | "
                        f"Text: {page['text_length']} chars | "
                        f"{page['url']}"
                    )

                print("\n[PASS] Crawl limits respected")
                print("[PASS] Returned page data validated")

            except CrawlError as error:

                reports.append({
                    "domain": domain,
                    "status": "FAILED",
                    "error": str(error)
                })

                print("[FAILED]", domain, str(error))


    total_time = round(
        time.perf_counter() - start_time,
        2
    )

    output = {
        "total_domains": len(DOMAINS),
        "execution_seconds": total_time,
        "results": reports
    }

    output_path = Path("temp/crawler_report.json")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("FINAL CRAWLER SUMMARY")
    print("=" * 60)

    for report in reports:

        print(
            f"{report['domain']:20} | "
            f"{report['status']:10} | "
            f"Pages: {report.get('successful_pages', 0)}"
        )

    print("\nTotal execution time:", total_time, "seconds")

    print("Report saved to:", output_path)

    print("\n--- Integrated Crawler Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_integrated_crawler())