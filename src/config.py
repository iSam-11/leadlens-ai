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

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()