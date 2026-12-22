from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """应用配置，默认值可以直接用于本机演示环境。"""

    app_name: str = "校园维修服务平台"
    app_version: str = "1.0.0"

    database_host: str = "127.0.0.1"
    database_port: int = 3307
    database_user: str = "root"
    database_password: str = ""
    database_name: str = "campus_repair"

    jwt_secret: str = "campus-repair-platform-2027-change-this-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 120

    seed_demo: bool = True
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        user = quote_plus(self.database_user)
        password = quote_plus(self.database_password)
        auth = f"{user}:{password}" if password else user
        return (
            f"mysql+pymysql://{auth}@{self.database_host}:{self.database_port}/"
            f"{self.database_name}?charset=utf8mb4"
        )

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
