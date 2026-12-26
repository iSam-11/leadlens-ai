import asyncio

from unittest.mock import AsyncMock

from src.agent import EnrichmentAgent
from src.schemas import (
    CompanyProfile,
    LeadershipMember
)
from src.confidence import calculate_confidence


async def main():

    print("\n--- Enrichment Agent Check ---\n")

    profile = CompanyProfile(
        domain="example.com",
        company_name="Example Cloud",
        company_overview=(
            "Example Cloud provides managed databases. "
            "Its platform helps developers build applications."
        ),
        ideal_customer_profile=(
            "Startups and software developers"
        ),
        contact_emails=[
            "support@example.com"
        ],
        leadership=[
            LeadershipMember(
                name="Jane Smith",
                role="CEO"
            )
        ],
        sources=[
            "https://example.com/about"
        ]
    )

    agent = EnrichmentAgent()

    missing = agent.identify_missing_fields(profile)

    assert "linkedin_profiles" in missing

    print("[PASS] Missing information identified")

    initial_score = calculate_confidence(profile)

    print("[PASS] Initial confidence:", initial_score)

    # Simulated search result for deterministic testing.

    agent.enricher.find_linkedin = AsyncMock(
        return_value=(
            "https://www.linkedin.com/in/example-test-profile"
        )
    )

    result = await agent.enrich(profile)

    assert result.leadership[0].linkedin_url

    print("[PASS] Missing LinkedIn profile enriched")

    assert result.confidence_score > initial_score

    print("[PASS] Confidence score increased")

    assert 0 <= result.confidence_score <= 1

    print("[PASS] Confidence range validated")

    await agent.enrich(result)

    assert (
        agent.enricher.find_linkedin.await_count == 1
    )

    print("[PASS] Unnecessary search avoided")

    print("\nFinal confidence:", result.confidence_score)

    print("\n--- Enrichment Agent Check Passed ---")


if __name__ == "__main__":

    asyncio.run(main())