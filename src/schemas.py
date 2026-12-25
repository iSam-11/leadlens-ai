from pydantic import BaseModel, Field


class LeadershipMember(BaseModel):
    name: str
    role: str
    linkedin_url: str | None = None


class CompanyProfile(BaseModel):
    domain: str

    company_name: str | None = None
    company_overview: str | None = None
    ideal_customer_profile: str | None = None

    contact_emails: list[str] = Field(default_factory=list)

    leadership: list[LeadershipMember] = Field(
        default_factory=list
    )

    confidence_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )

    sources: list[str] = Field(default_factory=list)

    errors: list[str] = Field(default_factory=list)