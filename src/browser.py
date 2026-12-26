from playwright.async_api import async_playwright

from urllib.parse import urlsplit

from src.url_safety import validate_public_url
from src.exceptions import UnsafeURLError

from src.config import settings
from src.logger import get_logger
from src.exceptions import CrawlError


logger = get_logger("browser")


class BrowserManager:

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
    async def handle_request(self, route):

        request = route.request

        url = request.url

        scheme = urlsplit(url).scheme

        if scheme in ("data", "blob", "about"):
            await route.continue_()
            return

        if scheme not in ("http", "https"):
            await route.abort()
            return

        try:

            await validate_public_url(url)

        except UnsafeURLError:

            logger.warning(
                "Unsafe browser request blocked: %s",
                url
            )

            await route.abort()

            return

        await route.continue_()

    async def start(self):

        try:
            logger.info("Starting Playwright browser")

            self.playwright = await async_playwright().start()

            self.browser = await self.playwright.chromium.launch(
                headless=True
            )

            self.context = await self.browser.new_context(
                user_agent=settings.crawler_user_agent,
                service_workers="block"
            )

            await self.context.route(
                    "**/*",
                    self.handle_request
            )

            self.context.set_default_timeout(
                settings.page_timeout
            )

            logger.info("Browser initialized successfully")

        except Exception as error:

            await self.close()

            raise CrawlError(
                "Failed to initialize browser"
            ) from error

    async def new_page(self):

        if self.context is None:
            raise CrawlError("Browser is not initialized")

        page = await self.context.new_page()

        logger.debug("New browser page created")

        return page

    async def close(self):

        try:
            if self.context:
                await self.context.close()

        finally:
            try:
                if self.browser:
                    await self.browser.close()

            finally:
                if self.playwright:
                    await self.playwright.stop()

                self.context = None
                self.browser = None
                self.playwright = None

        logger.info("Browser resources released")

    async def __aenter__(self):

        await self.start()

        return self

    async def __aexit__(
        self, exc_type, exc_value, traceback
    ):

        await self.close()