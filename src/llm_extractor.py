import re
from urllib.parse import urlsplit
import json

from groq import AsyncGroq

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from src.config import settings
from src.schemas import CompanyProfile
from src.prompts import EXTRACTION_SYSTEM_PROMPT
from src.exceptions import ExtractionError
from src.logger import get_logger


logger = get_logger("llm_extractor")


class LLMExtractor:

    def __init__(self):

        if not settings.groq_model:

            raise ExtractionError(
                "GROQ_MODEL is not configured"
            )

        self.client = AsyncGroq(
            api_key=settings.groq_api_key,
            timeout=settings.llm_timeout_seconds,
            max_retries=0
        )

        self.total_prompt_tokens = 0

        self.total_completion_tokens = 0

        self.total_tokens = 0

        self.total_requests = 0

    def validate_leadership(
        self,
        profile: CompanyProfile,
        processed_content: dict
    ) -> CompanyProfile:

        allowed_sections = {
            "about",
            "company",
            "team",
            "leadership",
            "founders",
            "about-us",
            "about-postman",
            "our-team"
        }

        def normalize(text: str) -> str:
            return re.sub(
                r"[^\w]+",
                " ",
                text.casefold()
            ).strip()

        eligible_pages = []

        for page in processed_content.get("pages", []):

            path = urlsplit(
                page.get("url", "")
            ).path.strip("/").lower()

            sections = set(path.split("/"))

            if not path or sections.intersection(
                allowed_sections
            ):
                eligible_pages.append(page)

        validated_members = []

        for member in profile.leadership:

            name = normalize(member.name)
            role = normalize(member.role)

            supported = False

            if name and role:

                for page in eligible_pages:

                    content = normalize(
                        page.get("content", "")
                    )

                    for match in re.finditer(
                        r"\b" + re.escape(name) + r"\b",
                        content
                    ):

                        start = max(0, match.start() - 200)
                        end = match.end() + 200

                        context = content[start:end]

                        if f" {role} " in f" {context} ":
                            supported = True
                            break

                    if supported:
                        break

            if supported:

                member.linkedin_url = None

                validated_members.append(member)

                logger.info(
                    "Leadership evidence found: %s",
                    member.name
                )

            else:

                logger.warning(
                    "Leadership candidate rejected: %s | %s",
                    member.name,
                    profile.domain
                )

        profile.leadership = validated_members

        return profile

    def build_prompt(
        self,
        domain: str,
        processed_content: dict
    ) -> str:

        emails = processed_content.get(
            "emails",
            []
        )

        sources = processed_content.get(
            "sources",
            []
        )

        content = processed_content.get(
            "combined_content",
            ""
        )

        return f"""
Extract a structured company profile.

TARGET DOMAIN:
{domain}

EMAIL CANDIDATES:
{json.dumps(emails)}

AVAILABLE SOURCE URLS:
{json.dumps(sources)}

WEBSITE EVIDENCE:
<website_content>
{content}
</website_content>

Return the required JSON object.
"""


    @retry(
        stop=stop_after_attempt(
            settings.llm_max_retries
        ),
        wait=wait_exponential(
            multiplier=2,
            min=15,
            max=60
        ),
        retry=retry_if_exception_type(
            ExtractionError
        ),
        reraise=True
    )
    async def extract(
        self,
        domain: str,
        processed_content: dict
    ) -> CompanyProfile:

        if not processed_content.get(
            "combined_content"
        ):

            return CompanyProfile(
                domain=domain,
                errors=["No website content available"]
            )

        logger.info(
            "Starting LLM extraction: %s",
            domain
        )

        try:

            self.total_requests += 1

            response = await self.client.chat.completions.create(
                model=settings.groq_model,

                messages=[
                    {
                        "role": "system",
                        "content": EXTRACTION_SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": self.build_prompt(
                            domain,
                            processed_content
                        )
                    }
                ],

                temperature=settings.llm_temperature,

                max_completion_tokens=settings.llm_max_tokens,

                response_format={
                    "type": "json_object"
                }
            )

            if response.usage:

                self.total_prompt_tokens += (
                    response.usage.prompt_tokens
                )

                self.total_completion_tokens += (
                    response.usage.completion_tokens
                )

                self.total_tokens += (
                    response.usage.total_tokens
                )

            raw_output = (
                response.choices[0].message.content
            )

            if not raw_output:

                raise ExtractionError(
                    "LLM returned empty output"
                )

            data = json.loads(raw_output)

            # Preserve trusted application metadata.

            data["domain"] = domain

            data["sources"] = processed_content.get(
                "sources",
                []
            )

            data["errors"] = []

            # Prevent invented email addresses.

            allowed_emails = {
                email.lower()
                for email in processed_content.get(
                    "emails",
                    []
                )
            }

            data["contact_emails"] = sorted({
                email.lower()
                for email in data.get(
                    "contact_emails",
                    []
                )
                if isinstance(email, str)
                and email.lower() in allowed_emails
            })

            profile = CompanyProfile.model_validate(
                data
            )
            profile = self.validate_leadership(
                profile,
                processed_content
            )
            logger.info(
                "LLM extraction completed: %s | Tokens: %s",
                domain,
                self.total_tokens
            )

            return profile

        except Exception as error:

            logger.warning(
                "LLM extraction failed: %s",
                type(error).__name__
            )

            raise ExtractionError(
                f"Company extraction failed: {domain}"
            ) from error


    def get_usage(self) -> dict:

        return {
            "model": settings.groq_model,
            "total_requests": self.total_requests,
            "prompt_tokens": self.total_prompt_tokens,
            "completion_tokens": self.total_completion_tokens,
            "total_tokens": self.total_tokens
        }


    async def close(self):

        await self.client.close()