"""Client configuration loader."""

import os
from pathlib import Path
from typing import Optional
import yaml
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Global app settings from environment."""

    llm_provider: str = "gemini"  # Default: FREE Gemini (60 req/min)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    google_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"
    gemini_embedding_model: str = "text-embedding-004"

    database_url: str = "postgresql://postgres:password@localhost:5432/ai_frontdesk"

    google_sheets_key: str = "google-service-account.json"

    n8n_webhook_url: str = ""
    n8n_webhook_secret: str = ""

    admin_username: str = "admin"
    admin_password: str = "changeme"

    rate_limit_per_ip_per_minute: int = 20
    rate_limit_per_session_per_day: int = 100

    host: str = "0.0.0.0"
    port: int = 8000
    environment: str = "development"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


def load_client_config(client_id: str) -> dict:
    """Load client config from YAML."""
    config_path = Path(__file__).parent.parent.parent / "clients" / client_id / "config.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    with open(config_path) as f:
        return yaml.safe_load(f)


def get_settings() -> Settings:
    """Get global settings."""
    return Settings()
