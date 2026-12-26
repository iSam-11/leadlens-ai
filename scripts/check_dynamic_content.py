import asyncio

from src.browser import BrowserManager
from src.crawler import WebCrawler


async def test_dynamic_content():

    print("\n--- Dynamic Content Check ---\n")

    async with BrowserManager() as browser:

        crawler = WebCrawler(browser)

        page = await browser.new_page()

        await page.set_content(
            """
            <html>
                <body>

                    <h1>Static Content</h1>

                    <div id="dynamic"></div>

                    <script>
                        setTimeout(function() {
                            document.getElementById(
                                "dynamic"
                            ).innerText =
                                "JavaScript Generated Content";
                        }, 1000);
                    </script>

                </body>
            </html>
            """
        )

        initial_text = await page.locator("body").inner_text()

        assert "Static Content" in initial_text

        print("[PASS] Static content retrieved")

        await page.get_by_text(
            "JavaScript Generated Content",
            exact=True
        ).wait_for(timeout=5000)

        rendered_text = await page.locator("body").inner_text()

        assert "JavaScript Generated Content" in rendered_text

        print("[PASS] JavaScript content rendered")

        print("\nRendered text:")
        print(rendered_text)

        await page.close()

        # Real website test

        result = await crawler.fetch_page(
            "https://supabase.com"
        )

        assert result["visible_text"].strip()

        print("\n[PASS] Website text extracted")

        print(
            "HTML length:",
            len(result["html"])
        )

        print(
            "Visible text length:",
            len(result["visible_text"])
        )

        print("\nText preview:")
        print(result["visible_text"][:500])

    print("\n--- Dynamic Content Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_dynamic_content())