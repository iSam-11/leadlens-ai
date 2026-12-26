import asyncio
import json

from src.llm_extractor import LLMExtractor
from src.schemas import CompanyProfile


async def main():

    print("\n--- LLM Extraction Check ---\n")

    sample_content = {
        "combined_content": """
SOURCE: https://example.com/about

Example Cloud is a software company that provides
managed cloud databases and developer infrastructure.

Its products help startups, software developers,
and enterprise engineering teams build scalable
applications.

The company was founded by Jane Smith,
who currently serves as Chief Executive Officer.

John Miller serves as Chief Technology Officer.

General support inquiries can be sent to
support@example.com.

Business inquiries can be sent to
sales@example.com.
""",

        "emails": [
            "support@example.com",
            "sales@example.com"
        ],

        "sources": [
            "https://example.com/about"
        ]
    }

    extractor = LLMExtractor()

    try:

        profile = await extractor.extract(
            "example.com",
            sample_content
        )

        assert isinstance(
            profile,
            CompanyProfile
        )

        print("[PASS] Pydantic validation")

        assert profile.domain == "example.com"

        print("[PASS] Domain preserved")

        assert profile.company_overview

        print("[PASS] Company overview extracted")

        assert profile.ideal_customer_profile

        print("[PASS] ICP extracted")

        assert set(profile.contact_emails).issubset(
            set(sample_content["emails"])
        )

        print("[PASS] Email evidence validation")

        assert 0 <= profile.confidence_score <= 1

        print("[PASS] Confidence score validated")

        print("\n--- Generated Company Profile ---\n")

        print(
            profile.model_dump_json(indent=4)
        )

        print("\n--- Token Usage ---\n")

        print(
            json.dumps(
                extractor.get_usage(),
                indent=4
            )
        )

        print("\n--- LLM Extraction Check Passed ---")

    finally:

        await extractor.close()


if __name__ == "__main__":

    asyncio.run(main())