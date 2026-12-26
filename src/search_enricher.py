import re

from urllib.parse import urlsplit

from tavily import AsyncTavilyClient

from src.config import settings
from src.logger import get_logger


logger = get_logger("search_enricher")


class SearchEnricher:

    def __init__(self):

        self.client = AsyncTavilyClient(
            api_key=settings.tavily_api_key
        )

        self.total_searches = 0


    async def search(self, query: str) -> list[dict]:

        try:

            self.total_searches += 1

            logger.info("Tavily search: %s", query)

            response = await self.client.search(
                query=query,
                search_depth="basic",
                max_results=settings.tavily_max_results,
                include_answer=False,
                include_raw_content=False
            )

            return response.get("results", [])

        except Exception as error:

            logger.warning(
                "Search failed: %s",
                type(error).__name__
            )

            return []


    def is_linkedin_profile(self, url: str) -> bool:

        parsed = urlsplit(url)

        hostname = parsed.hostname or ""

        return (
            parsed.scheme == "https"
            and (
                hostname == "linkedin.com"
                or hostname.endswith(".linkedin.com")
            )
            and parsed.path.startswith("/in/")
        )


    def normalize_text(self, text: str) -> str:

        return re.sub(
            r"[^a-z0-9]+",
            " ",
            text.lower()
        ).strip()


    async def find_linkedin(
        self,
        name: str,
        company: str,
        role: str
    ) -> str | None:

        query = (
            f'"{name}" "{company}" '
            f'{role} site:linkedin.com/in/'
        )

        results = await self.search(query)

        normalized_name = self.normalize_text(name)

        normalized_company = self.normalize_text(company)

        for result in results:

            url = result.get("url", "")

            if not self.is_linkedin_profile(url):
                continue

          

            title = self.normalize_text(
                result.get("title") or ""
            )

            content = self.normalize_text(
                result.get("content") or ""
            )

            evidence = f"{title} {content}"

            name_matches = (
                 f" {normalized_name} " in f" {title} "
            )

            company_matches = (
                f" {normalized_company} " in f" {evidence} "
            )

            if name_matches and company_matches:

                return url

            logger.debug(
                "Rejected LinkedIn candidate: %s | %s",
                name,
                url
            )

        return None