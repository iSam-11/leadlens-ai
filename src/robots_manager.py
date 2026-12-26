import asyncio
import time

from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from src.config import settings
from src.exceptions import (
    RobotsDeniedError,
    CrawlError
)
from src.url_safety import validate_public_url
from src.logger import get_logger


logger = get_logger("robots_manager")


class RobotsManager:

    def __init__(self, browser):

        self.browser = browser

        self.cache = {}

        self.last_request = {}


    def get_origin(self, url: str) -> str:

        parsed = urlsplit(url)

        return f"{parsed.scheme}://{parsed.netloc}"


    async def load_rules(
        self,
        url: str
    ) -> RobotFileParser:

        origin = self.get_origin(url)

        if origin in self.cache:

            return self.cache[origin]

        robots_url = f"{origin}/robots.txt"

        await validate_public_url(robots_url)

        parser = RobotFileParser()

        parser.set_url(robots_url)

        logger.info(
            "Checking robots.txt: %s",
            robots_url
        )

        response = None

        try:

            response = await self.browser.context.request.get(
                robots_url,
                timeout=settings.robots_timeout_seconds * 1000,
                max_redirects=0
            )

            status = response.status

            if status == 200:

                content = await response.text()

                parser.parse(content.splitlines())

            elif status in (404, 410):

                parser.parse([
                    "User-agent: *",
                    "Allow: /"
                ])

            else:

                parser.parse([
                    "User-agent: *",
                    "Disallow: /"
                ])

                logger.warning(
                    "Robots.txt unavailable: HTTP %s",
                    status
                )

        except Exception as error:

            logger.warning(
                "Unable to retrieve robots.txt: %s",
                error
            )

            parser.parse([
                "User-agent: *",
                "Disallow: /"
            ])

        finally:

            if response is not None:

                await response.dispose()

        self.cache[origin] = parser

        self.last_request[origin] = time.monotonic()

        return parser


    async def ensure_allowed(self, url: str):

        parser = await self.load_rules(url)

        allowed = parser.can_fetch(
            settings.crawler_user_agent,
            url
        )

        if not allowed:

            raise RobotsDeniedError(
                f"Crawling disallowed: {url}"
            )

        logger.debug(
            "Robots.txt permits crawling: %s",
            url
        )


    async def wait_before_request(self, url: str):

        parser = await self.load_rules(url)

        origin = self.get_origin(url)

        crawl_delay = parser.crawl_delay(
            settings.crawler_user_agent
        )

        request_rate = parser.request_rate(
            settings.crawler_user_agent
        )

        delay = max(
            settings.crawl_delay_seconds,
            float(crawl_delay or 0)
        )

        if request_rate and request_rate.requests > 0:

            delay = max(
                delay,
                request_rate.seconds / request_rate.requests
            )

        previous_request = self.last_request.get(origin)

        if previous_request is not None:

            elapsed = time.monotonic() - previous_request

            remaining = delay - elapsed

            if remaining > 0:

                await asyncio.sleep(remaining)

        self.last_request[origin] = time.monotonic()