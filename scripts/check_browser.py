import asyncio

from src.browser import BrowserManager
from src.exceptions import CrawlError


async def test_browser():

    print("\n--- Browser Management Check ---\n")

    manager = BrowserManager()

    # Test 1: Browser not initialized

    try:
        await manager.new_page()

    except CrawlError:
        print("[PASS] Uninitialized browser handled")

    else:
        raise AssertionError(
            "Uninitialized browser was not rejected"
        )

    # Test 2: Browser initialization

    async with manager as browser:

        assert browser.browser.is_connected()

        print("[PASS] Browser launched successfully")

        # Test 3: Page creation

        page = await browser.new_page()

        print("[PASS] Browser page created")

        # Test 4: HTML rendering

        await page.set_content(
            """
            <html>
                <head>
                    <title>LeadLens AI Test</title>
                </head>
                <body>
                    <h1>Browser is working</h1>
                </body>
            </html>
            """
        )

        title = await page.title()

        assert title == "LeadLens AI Test"

        print("[PASS] HTML rendered successfully")

        print(f"Page title: {title}")

        await page.close()

    # Test 5: Resource cleanup

    assert manager.browser is None
    assert manager.context is None
    assert manager.playwright is None

    print("[PASS] Browser resources cleaned up")

    print("\n--- Browser Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_browser())