import json

from pathlib import Path

from src.schemas import CompanyProfile


def main():

    print("\n--- Final Output Validation ---\n")

    output_path = Path("output.json")

    assert output_path.exists(), "output.json not found"

    print("[PASS] Output file exists")

    with output_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        report = json.load(file)

    print("[PASS] Valid JSON format")

    expected_domains = {
        "postman.com",
        "supabase.com",
        "vapi.ai"
    }

    results = report["results"]

    actual_domains = {
        result["domain"]
        for result in results
    }

    assert actual_domains == expected_domains

    assert len(results) == len(expected_domains)

    assert report["total_domains"] == len(results)

    print("[PASS] All three unique domains present")

    successful = 0

    for result in results:

        profile = CompanyProfile.model_validate(
            result
        )

        print(f"\nDomain: {profile.domain}")

        print("Company:", profile.company_name)

        print("Overview:", profile.company_overview)

        print("ICP:", profile.ideal_customer_profile)

        print("Emails:", profile.contact_emails)

        print("Leadership members:", len(profile.leadership))

        print("Confidence:", profile.confidence_score)

        print("Sources:", len(profile.sources))

        print("Errors:", len(profile.errors))

        assert 0 <= profile.confidence_score <= 1

        if profile.company_overview:

            successful += 1

            print("[PASS] Company overview available")

        else:

            print("[WARNING] Company overview missing")

        if not profile.ideal_customer_profile:

            print("[WARNING] ICP missing")

        if not profile.leadership:

            print("[WARNING] Leadership information missing")

        if not profile.contact_emails:

            print("[WARNING] No public contact emails found")

    assert report["successful_domains"] == successful

    assert report["failed_domains"] == len(results) - successful

    print("\n--- Execution Statistics ---")

    print("Successful domains:", successful)

    print("Total domains:", len(results))

    print("Execution seconds:", report["execution_seconds"])

    print("LLM usage:", report["llm_usage"])

    print("Search usage:", report["search_usage"])

    print("\n[PASS] All company profiles schema validated")

    if successful == len(expected_domains):

        print("\n--- All Domains Successfully Processed ---")

    else:

        print("\n--- Partial Success: Review Missing Information ---")


if __name__ == "__main__":

    main()