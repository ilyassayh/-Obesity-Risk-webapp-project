from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    """
    Centralized, env-driven configuration.
    Loads values from environment and optional .env file.
    """
    APP_NAME: str = "Obesity Risk API"
    APP_VERSION: str = "1.1"
    LOG_LEVEL: str = "INFO"

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/obesitydb"

    # JWT
    JWT_SECRET: str = Field(default="CHANGE_ME_PLEASE", min_length=8)
    JWT_ALG: str = "HS256"
    JWT_EXPIRES_MIN: int = 120

    # ML
    MODEL_DIR: str = "model"

    # CORS
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["*"])
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = Field(default_factory=lambda: ["*"])
    CORS_ALLOW_HEADERS: List[str] = Field(default_factory=lambda: ["*"])

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
