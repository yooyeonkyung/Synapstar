from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo root locally (backend/app/core -> repo); "/" in the container, where data is mounted at /data.
_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_user: str = "synapstar"
    postgres_password: str = "synapstar"
    postgres_db: str = "synapstar"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    data_dir: Path = _ROOT / "data"
    domain_file: str = "domain/traditional_ml.json"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def domain_path(self) -> Path:
        return self.data_dir / self.domain_file


@lru_cache
def get_settings() -> Settings:
    return Settings()
