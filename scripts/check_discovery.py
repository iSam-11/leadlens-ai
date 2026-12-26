import asyncio

from src.browser import BrowserManager
from src.crawler import WebCrawler
from src.discovery import discover_internal_links


async def test_discovery():

    print("\n--- Internal Link Discovery Check ---\n")

    # Test 1: Controlled HTML

    html = """
    <html>
        <body>
            <a href="/about">About</a>
            <a href="/contact">Contact</a>
            <a href="/team">Team</a>

            <a href="/about">Duplicate</a>
            <a href="/about#mission">Mission</a>
            <a href="/about?utm_source=test">Tracking</a>

            <a href="https://google.com">External</a>
            <a href="mailto:info@example.com">Email</a>
            <a href="/logo.png">Image</a>
            <a href="#section">Section</a>
        </body>
    </html>
    """

    links = discover_internal_links(
        html,
        "https://example.com"
    )

    expected = [
        "https://example.com/about",
        "https://example.com/contact",
        "https://example.com/team"
    ]

    assert links == expected

    print("[PASS] Internal links discovered")
    print("[PASS] Relative URLs converted")
    print("[PASS] Duplicate links removed")
    print("[PASS] External and unnecessary links excluded")

    print("\nDiscovered links:")

    for link in links:
        print(link)

    # Test 2: Real website

    async with BrowserManager() as browser:

        crawler = WebCrawler(browser)

        result = await crawler.fetch_page(
            "https://supabase.com"
        )

        links = discover_internal_links(
            result["html"],
            result["final_url"]
        )

        assert len(links) > 0

        print("\n[PASS] Real website links discovered")

        print("Total internal links:", len(links))

        print("\nFirst 15 links:")

        for link in links[:15]:
            print(link)

    print("\n--- Discovery Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_discovery())