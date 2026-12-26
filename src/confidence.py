from src.schemas import CompanyProfile


def calculate_confidence(
    profile: CompanyProfile
) -> float:

    score = 0.0

    if profile.company_name:
        score += 0.10

    if profile.company_overview:
        score += 0.25

    if profile.ideal_customer_profile:
        score += 0.20

    if profile.contact_emails:
        score += 0.15

    if profile.leadership:
        score += 0.15

    if any(
        member.linkedin_url
        for member in profile.leadership
    ):
        score += 0.05

    if profile.sources:
        score += 0.10

    return round(min(score, 1.0), 2)