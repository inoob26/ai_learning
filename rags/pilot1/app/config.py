from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PG_DSN: PostgresDsn = "postgresql://test:testpass@localhost:5440/test"
    LOG_LEVEL: str = "INFO"
    EMBEDDING_MODEL: str = "sentence-transformers/distiluse-base-multilingual-cased-v1"

    # Why one uniform LLM config: both Ollama and OpenAI speak the OpenAI
    # chat-completions protocol. Switching providers means changing
    # LLM_BASE_URL (and key/model) in .env — no code change.
    # Ollama:  LLM_BASE_URL=http://localhost:11434/v1   LLM_API_KEY=ollama
    # OpenAI:  LLM_BASE_URL=https://api.openai.com/v1   LLM_API_KEY=sk-...
    LLM_BASE_URL: str = "http://localhost:11434/v1"
    LLM_API_KEY: str = "ollama"
    LLM_MODEL: str = "llama3.2"

    DB_POOL_MIN_CONN: int = 1
    DB_POOL_MAX_CONN: int = 10

    model_config = SettingsConfigDict(case_sensitive=False)


settings = Settings()
