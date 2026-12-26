from src.url_safety import validate_public_url
from src.robots_manager import RobotsManager

from src.retry_policy import crawl_retry
from src.failure_detector import (
    validate_http_status,
    validate_page_content
)
from playwright.async_api import (
    TimeoutError as PlaywrightTimeoutError
)
from playwright.async_api import Page

from src.browser import BrowserManager
from src.config import settings
from src.logger import get_logger

from src.exceptions import (
    CrawlError,
    PageTimeoutError,
    PageNotFoundError,
    BotBlockedError
)


logger = get_logger("crawler")


class WebCrawler:

    def __init__(self, browser: BrowserManager):

        self.browser = browser
        self.robots = RobotsManager(browser)

    async def wait_for_dynamic_content(self, page: Page):

        try:

            await page.wait_for_load_state(
                "networkidle",
                timeout=settings.dynamic_content_timeout
            )

            logger.debug("Network activity stabilized")

        except PlaywrightTimeoutError:

            logger.debug(
                "Network remained active; continuing with available content"
            )

    
    @crawl_retry
    async def fetch_page(self, url: str) -> dict:
        page = None

        try:

            logger.info("Fetching page: %s", url)

            await validate_public_url(url)

            await self.robots.ensure_allowed(url)

            await self.robots.wait_before_request(url)

            page = await self.browser.new_page()
            

            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=settings.page_timeout
            )

            if response is None:
                raise CrawlError("No HTTP response received")

            status_code = response.status

            validate_http_status(status_code)

            # title = await page.title()

            # html = await page.content()
            await validate_public_url(page.url)

            await self.robots.ensure_allowed(page.url)
            await self.wait_for_dynamic_content(page)
            
            title = await page.title()
            html = await page.content()
            visible_text = await page.locator("body").inner_text()
            validate_page_content(title, visible_text)     
            
            result = {
                "requested_url": url,
                "final_url": page.url,
                "status_code": status_code,
                "title": title,
                "html": html,
                "visible_text": visible_text
            }        
            # result = {
            #     "requested_url": url,
            #     "final_url": page.url,
            #     "status_code": status_code,
            #     "title": title,
            #     "html": html
            # }

            logger.info(
                "Page fetched successfully: %s",
                page.url
            )

            return result

        except PlaywrightTimeoutError as error:

            raise PageTimeoutError(
                f"Page loading timed out: {url}"
            ) from error

        except CrawlError:
            raise

        except Exception as error:

            raise CrawlError(
                f"Failed to fetch page: {url}"
            ) from error

        finally:

            if page is not None:

                try:
                    await page.close()

                except Exception:
                    logger.warning("Failed to close browser page")