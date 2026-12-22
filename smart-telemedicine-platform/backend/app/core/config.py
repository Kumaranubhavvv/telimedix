
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


class Settings(BaseSettings):

    # DATABASE SETTINGS
    DATABASE_URL: str

    # JWT SECURITY SETTINGS
    SECRET_KEY: str
    ACCESS_TOKEN_SECRET_KEY: str | None = None
    REFRESH_TOKEN_SECRET_KEY: str | None = None
    JWT_SECRET_KEY: str | None = None

    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # COOKIE SETTINGS
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"
    COOKIE_PATH: str = "/api/v1/auth"

    # FRONTEND SETTINGS
    FRONTEND_URL: str
    FRONTEND_RESET_PASSWORD_URL: str = (
        "http://localhost:5173/reset-password"
    )

    PASSWORD_RESET_EXPIRE_MINUTES: int = 15
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 15

    # EMAIL / SMTP SETTINGS
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    SMTP_FROM_EMAIL: str
    SMTP_FROM_NAME: str = "STVCP Support"

    # ENVIRONMENT CONFIGURATION
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        """Return a database URL without incompatible query parameters."""
        url = make_url(self.DATABASE_URL)
        query = dict(url.query)

        query.pop("sslmode", None)
        query.pop("channel_binding", None)

        return url.set(query=query).render_as_string(
            hide_password=False
        )

    @property
    def DATABASE_CONNECT_ARGS(self) -> dict[str, str]:
        """Enable TLS for hosted PostgreSQL databases."""
        url = make_url(self.DATABASE_URL)

        if url.host and url.host.lower() not in {
            "localhost",
            "127.0.0.1",
            "::1",
        }:
            return {"ssl": "require"}

        return {}


settings = Settings()
