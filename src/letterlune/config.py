"""Application settings loaded from environment / .env file."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """LetterLune configuration."""

    groq_api_key: str = ""
    db_path: str = "./letterlune.db"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
