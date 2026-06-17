from pathlib import Path

from pydantic_settings import BaseSettings

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ENV_FILE = _BACKEND_DIR / ".env"
_ENV_EXAMPLE = _BACKEND_DIR / ".env.example"


class Settings(BaseSettings):
    database_url: str = "sqlite:///./productivity.db"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    llm_timeout: float = 120.0
    llm_max_tokens: int = 8192
    llm_max_history_messages: int = 10
    cors_origins: str = "http://localhost:5173"

    class Config:
        env_file = str(_ENV_FILE if _ENV_FILE.exists() else _ENV_EXAMPLE)
        extra = "ignore"


settings = Settings()
