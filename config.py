from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_PROVIDER = "gemini"
DEFAULT_MODEL_NAME = "gemini-2.5-flash"
DEFAULT_CACHE_DIR = ".cache"
DEFAULT_NUM_ROUNDS = 8
DEFAULT_TELEMETRY_ENABLED = True
DEFAULT_SEMANTIC_CACHE_ENABLED = True
DEFAULT_SEMANTIC_CACHE_THRESHOLD = 0.50
DEFAULT_SEMANTIC_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PROVIDER: str = DEFAULT_PROVIDER
    GEMINI_API_KEY: str = ""
    MODEL_NAME: str = DEFAULT_MODEL_NAME
    ANSWER_MODEL: str | None = None
    JUDGE_MODEL: str | None = None
    CACHE_DIR: str = DEFAULT_CACHE_DIR
    NUM_ROUNDS: int = DEFAULT_NUM_ROUNDS
    TELEMETRY_ENABLED: bool = DEFAULT_TELEMETRY_ENABLED
    SEMANTIC_CACHE_ENABLED: bool = DEFAULT_SEMANTIC_CACHE_ENABLED
    SEMANTIC_CACHE_THRESHOLD: float = DEFAULT_SEMANTIC_CACHE_THRESHOLD
    SEMANTIC_EMBEDDING_MODEL: str = DEFAULT_SEMANTIC_EMBEDDING_MODEL

    @property
    def answer_model(self) -> str:
        return self.ANSWER_MODEL or self.MODEL_NAME

    @property
    def judge_model(self) -> str:
        return self.JUDGE_MODEL or self.MODEL_NAME

    @property
    def cache_dir(self) -> str:
        return self.CACHE_DIR


settings = Settings()
