import asyncio
import heapq

from src.url_utils import canonicalize_url
from urllib.parse import urlsplit


from src.config import settings
from src.crawler import WebCrawler
from src.discovery import (
    discover_internal_links,
    normalize_host
)
from src.prioritizer import (
    prioritize_links,
    get_page_category
)
from src.exceptions import (
    CrawlError,
    BotBlockedError,
    RateLimitError
)
from src.logger import get_logger


logger = get_logger("crawl_manager")


class CrawlManager:

    def __init__(self, crawler: WebCrawler):

        self.crawler = crawler

    async def crawl_domain(self, domain: str) -> dict:

        homepage = canonicalize_url(
              f"https://{domain}/"
        )

        allowed_host = normalize_host(domain)

        visited = set()

        queued = {homepage}

        pages = []

        errors = []

        attempts = 0

        category_counts = {
             "homepage": 1
        }
        queue = [
            (-1000, 0, homepage)
        ]

        logger.info("Starting domain crawl: %s", domain)

        while (
            queue
            and attempts < settings.max_pages_per_domain
        ):

            negative_score, depth, url = heapq.heappop(queue)

            if url in visited:
                continue

            if depth > settings.max_crawl_depth:
                continue

            visited.add(url)

            attempts += 1

            logger.info(
                "Attempt %s/%s | Depth %s | %s",
                attempts,
                settings.max_pages_per_domain,
                depth,
                url
            )

            try:
                
                result = await self.crawler.fetch_page(url)

                final_host = normalize_host(
                    urlsplit(result["final_url"]).hostname or ""
                )

                if final_host != allowed_host:

                    errors.append({
                        "url": url,
                        "error": "Redirected outside allowed domain"
                    })

                    continue

                visited.add(
                    canonicalize_url(result["final_url"])
                )   

                result["depth"] = depth

                result["priority_score"] = (
                    -negative_score
                )

                pages.append(result)

                if depth >= settings.max_crawl_depth:
                    continue

                links = discover_internal_links(
                    result["html"],
                    result["final_url"]
                )

                ranked_links = prioritize_links(links)

                # for link, score in ranked_links:

                for link, score in ranked_links:

                    link = canonicalize_url(link)    

                    if link in visited or link in queued:
                        continue

                    category = get_page_category(link)

                    current_count = category_counts.get(
                        category,
                        0
                    )

                    if (
                        current_count
                        >= settings.max_pages_per_category
                    ):
                        logger.debug(
                            "Category limit reached: %s | %s",
                            category,
                            link
                        )

                        continue

                    heapq.heappush(
                        queue,
                        (-score, depth + 1, link)
                    )

                    queued.add(link)

                    category_counts[category] = current_count + 1    

            
            except (BotBlockedError, RateLimitError) as error:

                logger.warning(
                    "Stopping domain crawl: %s | %s",
                    domain,
                    error
                )

                errors.append({
                    "url": url,
                    "error": str(error)
                })

                break

            except CrawlError as error:

                logger.warning(
                    "Page failed: %s | %s",
                    url,
                    error
                )

                errors.append({
                    "url": url,
                    "error": str(error)
                })

        logger.info(
            "Crawl completed: %s | Pages: %s | Errors: %s",
            domain,
            len(pages),
            len(errors)
        )

        return {
            "domain": domain,
            "attempted_pages": attempts,
            "successful_pages": len(pages),
            "pages": pages,
            "errors": errors
        }