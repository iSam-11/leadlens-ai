from pydantic import ValidationError
from src.schemas import CompanyProfile, LeadershipMember


print("\n--- Schema Validation Check ---")

# Test 1: Valid data

profile = CompanyProfile(
    domain="example.com",
    company_name="Example Company",
    company_overview="A software technology company.",
    leadership=[
        LeadershipMember(
            name="Sample Person",
            role="CEO"
        )
    ],
    confidence_score=0.85
)

print("\n[PASS] Valid company profile created")
print(profile.model_dump_json(indent=2))


# Test 2: Invalid confidence score

try:
    CompanyProfile(
        domain="example.com",
        confidence_score=1.5
    )

    print("[FAIL] Invalid confidence score accepted")

except ValidationError:
    print("[PASS] Invalid confidence score rejected")


# Test 3: Missing optional information

profile = CompanyProfile(domain="example.com")

assert profile.company_name is None
assert profile.leadership == []
assert profile.contact_emails == []

print("[PASS] Missing optional information handled")

print("\n--- Schema Check Complete ---")