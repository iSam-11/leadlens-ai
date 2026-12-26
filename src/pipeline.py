import time

from src.browser import BrowserManager
from src.crawler import WebCrawler
from src.crawl_manager import CrawlManager
from src.preprocessor import ContentPreprocessor
from src.llm_extractor import LLMExtractor
from src.agent import EnrichmentAgent
from src.schemas import CompanyProfile
from src.logger import get_logger


logger = get_logger("pipeline")


class LeadLensPipeline:

    def __init__(self):

        self.preprocessor = ContentPreprocessor()

        self.extractor = LLMExtractor()

        self.agent = EnrichmentAgent()


    async def process_domain(
        self,
        domain: str,
        crawl_manager: CrawlManager
    ) -> CompanyProfile:

        start_time = time.monotonic()

        logger.info("=" * 60)

        logger.info("Processing domain: %s", domain)

        profile = CompanyProfile(domain=domain)

        crawl_errors = []

        try:

            # Stage 1: Crawl website

            logger.info("Stage 1: Website crawling")

            crawl_result = await crawl_manager.crawl_domain(
                domain
            )

            pages = crawl_result.get("pages", [])

            crawl_errors = [
                f"{error.get('url', domain)}: "
                f"{error.get('error', 'Unknown error')}"
                for error in crawl_result.get("errors", [])
            ]

            if not pages:

                profile.errors.extend(crawl_errors)

                profile.errors.append(
                    "No website pages could be retrieved"
                )

                return profile


            # Stage 2: Content preprocessing

            logger.info("Stage 2: Content preprocessing")

            processed_content = (
                self.preprocessor.preprocess_pages(pages)
            )

            if not processed_content["combined_content"]:

                profile.errors.extend(crawl_errors)

                profile.errors.append(
                    "No usable website content found"
                )

                return profile


            # Stage 3: LLM extraction

            logger.info("Stage 3: LLM extraction")

            profile = await self.extractor.extract(
                domain,
                processed_content
            )

            profile.errors.extend(crawl_errors)


            # Stage 4: Intelligent enrichment

            logger.info("Stage 4: Search enrichment")

            profile = await self.agent.enrich(profile)

            return profile

        except Exception as error:

            logger.exception(
                "Domain processing failed: %s",
                domain
            )

            for crawl_error in crawl_errors:

                if crawl_error not in profile.errors:

                    profile.errors.append(crawl_error)

            profile.errors.append(
                f"{type(error).__name__}: {error}"
            )

            return profile

        finally:

            elapsed = time.monotonic() - start_time

            logger.info(
                "Domain processing finished: %s | %.2f seconds",
                domain,
                elapsed
            )


    async def run(
        self,
        domains: list[str]
    ) -> dict:

        start_time = time.monotonic()

        results = []

        try:

            async with BrowserManager() as browser:

                crawler = WebCrawler(browser)

                crawl_manager = CrawlManager(crawler)

                for domain in domains:

                    profile = await self.process_domain(
                        domain,
                        crawl_manager
                    )

                    results.append(profile)

        finally:

            await self.extractor.close()

        execution_seconds = round(
            time.monotonic() - start_time,
            2
        )

        successful = sum(
            1 for profile in results
            if profile.company_overview
        )

        return {
            "total_domains": len(domains),

            "successful_domains": successful,

            "failed_domains": len(domains) - successful,

            "execution_seconds": execution_seconds,

            "llm_usage": self.extractor.get_usage(),

            "search_usage": self.agent.get_usage(),

            "results": [
                profile.model_dump(mode="json")
                for profile in results
            ]
        }