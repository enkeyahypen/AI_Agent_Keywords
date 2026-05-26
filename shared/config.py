from enum import Enum
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class AutonomyMode(str, Enum):
    OBSERVE = "observe"
    SUGGEST = "suggest"
    AUTO_STAGING = "auto_staging"
    AUTO_PROD = "auto_prod"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./seo_agent.db"
    redis_url: str = "redis://localhost:6379/0"

    autonomy_mode: AutonomyMode = AutonomyMode.SUGGEST
    agent_paused: bool = False
    site_url: str = "https://herbsmagic.com"
    site_repo_path: str = "./demo-site"
    github_token: str = ""
    github_repo: str = ""
    github_default_branch: str = "main"
    github_staging_branch: str = "staging"

    google_application_credentials: str = ""
    gsc_site_url: str = ""
    ga4_property_id: str = ""

    gemini_api_key: str = ""
    openai_api_key: str = ""
    serpapi_key: str = ""
    pagespeed_api_key: str = ""

    meta_access_token: str = ""
    x_bearer_token: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    youtube_api_key: str = ""

    competitor_domains: str = ""
    brand_ontology_path: str = "./config/brand_ontology.json"
    health_disclaimer_path: str = "./config/health_disclaimer.txt"

    traffic_drop_pause_pct: float = 15.0
    min_commercial_words: int = 150
    max_keyword_density: float = 0.05
    prototype_mode: bool = True

    @property
    def competitor_list(self) -> list[str]:
        return [d.strip() for d in self.competitor_domains.split(",") if d.strip()]

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parent.parent


@lru_cache
def get_settings() -> Settings:
    return Settings()
