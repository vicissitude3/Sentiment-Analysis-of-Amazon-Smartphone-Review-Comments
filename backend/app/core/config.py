from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "ECom Sentiment Backend"
    app_version: str = "0.1.0"
    app_debug: bool = True
    api_prefix: str = "/api"
    app_secret_key: str = "change-me-in-local-env"

    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_db: str = "ecom_sentiment"
    mysql_user: str = "ecom_user"
    mysql_password: str = "ecom_password"

    cors_origins: list[str] = [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ]

    model_dir: Path = BACKEND_DIR / "artifacts" / "models"
    log_dir: Path = BACKEND_DIR / "artifacts" / "logs"
    figure_dir: Path = BACKEND_DIR / "artifacts" / "figures"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"
            "?charset=utf8mb4"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
