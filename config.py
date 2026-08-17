from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_MODEL_NAME = "gemini-2.5-flash"
DEFAULT_CACHE_DIR = ".cache"
DEFAULT_NUM_ROUNDS = 8
DEFAULT_PROVIDER = "gemini"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    GEMINI_API_KEY: str | None = None
    PROVIDER: str = DEFAULT_PROVIDER
    MODEL_NAME: str = DEFAULT_MODEL_NAME
    ANSWER_MODEL: str = DEFAULT_MODEL_NAME
    JUDGE_MODEL: str = DEFAULT_MODEL_NAME
    CACHE_DIR: str = DEFAULT_CACHE_DIR
    NUM_ROUNDS: int = DEFAULT_NUM_ROUNDS

    @property
    def cache_dir(self) -> str:
        return self.CACHE_DIR

    @property
    def answer_model(self) -> str:
        return self.ANSWER_MODEL or self.MODEL_NAME

    @property
    def judge_model(self) -> str:
        return self.JUDGE_MODEL or self.MODEL_NAME

    @property
    def model_name(self) -> str:
        return self.MODEL_NAME

    @property
    def provider(self) -> str:
        return self.PROVIDER


settings = Settings()
