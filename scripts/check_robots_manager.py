import asyncio

from urllib.robotparser import RobotFileParser

from src.browser import BrowserManager
from src.robots_manager import RobotsManager
from src.config import settings
from src.exceptions import RobotsDeniedError


async def test_robots_manager():

    print("\n--- Robots.txt Compliance Check ---\n")

    # Test 1: Simulated robots.txt rules

    parser = RobotFileParser()

    parser.parse([
        "User-agent: *",
        "Disallow: /private/",
        "Disallow: /admin/",
        "Allow: /products/",
        "Crawl-delay: 5"
    ])

    assert parser.can_fetch(
        settings.crawler_user_agent,
        "https://example.com/products/"
    )

    print("[PASS] Allowed page recognized")

    assert not parser.can_fetch(
        settings.crawler_user_agent,
        "https://example.com/private/"
    )

    print("[PASS] Restricted page recognized")

    assert parser.crawl_delay(
        settings.crawler_user_agent
    ) == 5

    print("[PASS] Crawl delay recognized")


    # Test 2: Manager enforcement using cached rules

    manager = RobotsManager(None)

    manager.cache["https://example.com"] = parser

    await manager.ensure_allowed(
        "https://example.com/products/"
    )

    print("[PASS] Manager accepts allowed page")

    try:

        await manager.ensure_allowed(
            "https://example.com/private/"
        )

    except RobotsDeniedError:

        print("[PASS] Manager rejects restricted page")

    else:

        raise AssertionError(
            "Restricted page was accepted"
        )


    # Test 3: Real website robots.txt

    async with BrowserManager() as browser:

        manager = RobotsManager(browser)

        url = "https://supabase.com/"

        rules = await manager.load_rules(url)

        allowed = rules.can_fetch(
            settings.crawler_user_agent,
            url
        )

        print("\nHomepage crawling allowed:", allowed)

        print(
            "Crawl delay:",
            rules.crawl_delay(
                settings.crawler_user_agent
            )
        )

        cached_rules = await manager.load_rules(url)

        assert rules is cached_rules

        print("[PASS] Robots.txt caching works")


    print("\n--- Robots.txt Compliance Check Complete ---")


if __name__ == "__main__":

    asyncio.run(test_robots_manager())