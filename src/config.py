import logging
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from src.constants import Domain

ROOT_DIR = Path(__file__).parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")
    APP_ENV: str = ""
    LOG_LEVEL: str = "INFO"

    OPENAI_API_KEY: str

    CONFLUENCE_URL: str
    CONFLUENCE_USER_EMAIL: str
    CONFLUENCE_API_TOKEN: str
    CONFLUENCE_SPACE_KEY: str
    CONFLUENCE_TOOL_K: int = 2

    LLM_MODEL: str = "gpt-4o-mini"
    LLM_TEMPERATURE: float = 0.2
    LLM_EMBEDDING_MODEL: str = "text-embedding-3-small"

    AGENT_MAX_ROUNDS: int = 5

    DB_COLLECTION: str = "Oncall-Assistance"

    SPLITTER_CHUNK_SIZE: int = 1000
    SPLITTER_OVERLAP: int = 100

    PG_HOST: str = "localhost"
    PG_PORT: str = "5432"
    PG_USER: str = "postgresql"
    PG_PASSWORD: str = "alpharius"

    OOR_API_URL: str = "https://app.one-offer-rank.prod.heu.group"

    SLACK_APP_TOKEN: str
    SLACK_BOT_TOKEN: str

    @property
    def postgresql(self):
        return f"postgresql+psycopg://{self.PG_USER}:{self.PG_PASSWORD}@{self.PG_HOST}:{self.PG_PORT}"

settings = Settings()


def setup_logging():
    logging.basicConfig(
        level=settings.LOG_LEVEL.upper(),
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
