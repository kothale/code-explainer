from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: SecretStr = SecretStr("")
    llm_model: str = "gemini-4-hydrogen"
    llm_backup_model: str = "gemini-3.5-flash-lite"
    database_path: str = "snippets.db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
