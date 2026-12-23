from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "sqlite:///./app.db"
    JWT_SECRET: str = "change_me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24

    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"

    @property
    def sqlite_path(self) -> Path:
        base = Path(__file__).resolve().parent.parent
        url = self.DATABASE_URL
        if url.startswith("sqlite:///"):
            rel = url.replace("sqlite:///", "")
            if not rel.startswith("/"):
                return base / rel
            return Path(rel)
        return base / "app.db"


settings = Settings()