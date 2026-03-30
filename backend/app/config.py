"""Application configuration using Pydantic Settings.

Reads configuration from environment variables or a .env file.
All settings are validated at startup to catch misconfigurations early.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        DATABASE_URL: Async PostgreSQL connection string.
        SECRET_KEY: JWT signing secret. Must be kept secure.
        ALGORITHM: JWT signing algorithm (default HS256).
        ACCESS_TOKEN_EXPIRE_MINUTES: JWT token TTL.
        OPENAI_API_KEY: OpenAI API key for AI features.
        SENDGRID_API_KEY: SendGrid key for email reminders.
        FROM_EMAIL: Sender email address for notifications.
        APP_NAME: Application display name.
        DEBUG: Enable debug mode.
    """

    DATABASE_URL: str = "postgresql+asyncpg://meridian:meridian_dev@localhost:5432/meridian"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    OPENAI_API_KEY: str = ""
    SENDGRID_API_KEY: str = ""
    FROM_EMAIL: str = "noreply@meridian.app"
    APP_NAME: str = "Meridian"
    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


settings = Settings()
