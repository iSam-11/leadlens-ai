from src.config import settings
from src.schemas import CompanyProfile
from src.search_enricher import SearchEnricher
from src.confidence import calculate_confidence
from src.logger import get_logger


logger = get_logger("agent")


class EnrichmentAgent:

    def __init__(self):

        self.enricher = SearchEnricher()


    def identify_missing_fields(
        self,
        profile: CompanyProfile
    ) -> list[str]:

        missing = []

        if not profile.company_name:
            missing.append("company_name")

        if not profile.company_overview:
            missing.append("company_overview")

        if not profile.ideal_customer_profile:
            missing.append("ideal_customer_profile")

        if not profile.contact_emails:
            missing.append("contact_emails")

        if not profile.leadership:
            missing.append("leadership")

        if any(
            not member.linkedin_url
            for member in profile.leadership
        ):
            missing.append("linkedin_profiles")

        return missing


    async def enrich(
        self,
        profile: CompanyProfile
    ) -> CompanyProfile:

        missing_fields = self.identify_missing_fields(
            profile
        )

        logger.info(
            "Missing fields for %s: %s",
            profile.domain,
            missing_fields
        )

        searches_used = 0

        if (
            settings.enrichment_enabled
            and "linkedin_profiles" in missing_fields
            and profile.company_name
        ):

            for member in profile.leadership:

                if member.linkedin_url:
                    continue

                if (
                    searches_used
                    >= settings.max_enrichment_searches
                ):
                    break

                searches_used += 1

                linkedin_url = (
                    await self.enricher.find_linkedin(
                        name=member.name,
                        company=profile.company_name,
                        role=member.role
                    )
                )

                if linkedin_url:

                    member.linkedin_url = linkedin_url

                    if linkedin_url not in profile.sources:
                        profile.sources.append(
                            linkedin_url
                        )

                    logger.info(
                        "LinkedIn candidate found: %s",
                        member.name
                    )

        profile.confidence_score = (
            calculate_confidence(profile)
        )

        logger.info(
            "Enrichment completed: %s | "
            "Confidence: %.2f | Searches: %s",
            profile.domain,
            profile.confidence_score,
            searches_used
        )

        return profile


    def get_usage(self) -> dict:

        return {
            "total_searches":
                self.enricher.total_searches
        }