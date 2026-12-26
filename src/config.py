from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):

    groq_api_key: str
    groq_model: str = ""

    tavily_api_key: str

    max_pages_per_domain: int = 8
    max_crawl_depth: int = 2
    page_timeout: int = 30000

    dynamic_content_timeout: int = 5000
    max_retry_attempts: int = 3
    retry_min_wait: int = 2
    retry_max_wait: int = 10
    crawl_delay_seconds: float = 1.0

    max_pages_per_category: int = 2

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    crawler_user_agent: str = "LeadLensAI"
    robots_timeout_seconds: int = 10
    max_chars_per_page: int = 12000
    max_total_content_chars: int = 40000
    min_content_chars: int = 100
    llm_temperature: float = 0.0
    llm_max_tokens: int = 2048
    llm_max_retries: int = 3
    llm_timeout_seconds: int = 60
    tavily_max_results: int = 3
    max_enrichment_searches: int = 3
    enrichment_enabled: bool = True
settings = Settings()

