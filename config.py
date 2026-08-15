from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_MODEL_NAME = "gemini-2.5-flash"
DEFAULT_OLLAMA_MODEL_NAME = "gemma3:4b"
DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_CACHE_DIR = ".cache"
DEFAULT_NUM_ROUNDS = 8
DEFAULT_REQUEST_DELAY = 0.0


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    GEMINI_API_KEY: str | None = None
    MODEL_NAME: str = DEFAULT_MODEL_NAME
    JUDGE_MODEL: str = DEFAULT_MODEL_NAME
    PROVIDER: Literal["gemini", "ollama"] = "gemini"
    OLLAMA_MODEL_NAME: str = DEFAULT_OLLAMA_MODEL_NAME
    OLLAMA_BASE_URL: str = DEFAULT_OLLAMA_BASE_URL
    CACHE_DIR: str = DEFAULT_CACHE_DIR
    NUM_ROUNDS: int = DEFAULT_NUM_ROUNDS
    REQUEST_DELAY: float = DEFAULT_REQUEST_DELAY

    @property
    def cache_dir(self) -> str:
        return self.CACHE_DIR

    @property
    def answer_model(self) -> str:
        if self.PROVIDER == "ollama":
            return self.OLLAMA_MODEL_NAME
        return self.MODEL_NAME

    @property
    def judge_model(self) -> str:
        if self.PROVIDER == "ollama":
            return self.OLLAMA_MODEL_NAME
        return self.JUDGE_MODEL


settings = Settings()
