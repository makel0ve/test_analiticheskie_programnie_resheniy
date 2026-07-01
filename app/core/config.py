from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Document Search API"
    database_url: str = "postgresql+asyncpg://postgres:postgres@postgres:5432/posts"
    elasticsearch_url: str = "http://elasticsearch:9200"
    elastic_index: str = "documents"
    csv_path: str = "posts.csv"

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
