import asyncio

from src.browser import BrowserManager
from src.crawler import WebCrawler
from src.discovery import discover_internal_links
from src.prioritizer import score_url, prioritize_links


async def test_prioritizer():

    print("\n--- Page Prioritization Check ---\n")

    # Test 1: Individual URL scoring

    assert score_url(
        "https://example.com/leadership"
    ) == 100

    assert score_url(
        "https://example.com/about-us"
    ) == 95

    assert score_url(
        "https://example.com/contact"
    ) == 90

    assert score_url(
        "https://example.com/blog"
    ) == 0

    assert score_url(
        "https://example.com/docs/products"
    ) == 0

    print("[PASS] Individual URL scoring")


    # Test 2: Prioritization

    links = [
        "https://example.com/blog",
        "https://example.com/products",
        "https://example.com/contact",
        "https://example.com/about",
        "https://example.com/leadership",
        "https://example.com/docs",
        "https://example.com/about"
    ]

    ranked_links = prioritize_links(links)

    assert len(ranked_links) == 4

    assert ranked_links[0] == (
        "https://example.com/leadership",
        100
    )

    print("[PASS] Links ranked correctly")
    print("[PASS] Low-priority links excluded")
    print("[PASS] Duplicate links removed")

    print("\nRanked links:")

    for url, score in ranked_links:
        print(f"{score:3} | {url}")


    # Test 3: Real website

    async with BrowserManager() as browser:

        crawler = WebCrawler(browser)

        result = await crawler.fetch_page(
            "https://supabase.com"
        )

        links = discover_internal_links(
            result["html"],
            result["final_url"]
        )

        ranked_links = prioritize_links(links)

        print("\nTotal discovered links:", len(links))

        print("Relevant links:", len(ranked_links))

        print("\nTop 10 prioritized pages:")

        for url, score in ranked_links[:10]:
            print(f"{score:3} | {url}")

        assert ranked_links

        print("\n[PASS] Real website prioritization")


    print("\n--- Prioritization Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_prioritizer())