"""Application settings loaded from environment variables and an optional .env file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_LLM_MODELS: dict[str, str] = {
    "gemini": "gemini-2.5-flash",
    "openai": "gpt-4o-mini",
    "ollama": "llama3.1",
}

DEFAULT_EMBEDDING_MODELS: dict[str, str] = {
    "huggingface": "sentence-transformers/all-MiniLM-L6-v2",
    "openai": "text-embedding-3-small",
    "gemini": "models/text-embedding-004",
}


class ConfigError(ValueError):
    """Raised when the configuration is missing a required value or is inconsistent."""


class Settings(BaseSettings):
    """All tunable values for ingestion, retrieval, generation and the UI."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # LLM
    llm_provider: Literal["gemini", "openai", "ollama"] = "gemini"
    llm_model: str = ""
    llm_temperature: float = Field(0.1, ge=0.0, le=1.0)
    llm_max_retries: int = Field(3, ge=1, le=10)
    google_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None
    ollama_base_url: str = "http://localhost:11434"

    # Embeddings and reranking
    embedding_provider: Literal["huggingface", "openai", "gemini"] = "huggingface"
    embedding_model: str = ""
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Paths
    data_dir: Path = Path("data")
    vector_store_dir: Path = Path("vector_store")

    # Chunking
    chunk_size: int = Field(800, ge=100)
    chunk_overlap: int = Field(120, ge=0)

    # Retrieval
    vector_top_k: int = Field(10, ge=1)
    bm25_top_k: int = Field(10, ge=1)
    vector_weight: float = Field(1.0, ge=0.0)
    bm25_weight: float = Field(1.0, ge=0.0)
    rrf_k: int = Field(60, ge=1)
    rerank_top_n: int = Field(4, ge=1)
    rerank_min_score: float = -5.0

    # Memory and logging
    memory_window: int = Field(6, ge=0)
    log_level: str = "INFO"

    @model_validator(mode="after")
    def _fill_defaults_and_check(self) -> "Settings":
        if not self.llm_model:
            self.llm_model = DEFAULT_LLM_MODELS[self.llm_provider]
        if not self.embedding_model:
            self.embedding_model = DEFAULT_EMBEDDING_MODELS[self.embedding_provider]
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
        return self

    def require_api_key(self, provider: str) -> str:
        """Return the API key for a hosted provider or raise a clear ConfigError."""
        key_map = {"gemini": ("GOOGLE_API_KEY", self.google_api_key), "openai": ("OPENAI_API_KEY", self.openai_api_key)}
        if provider not in key_map:
            return ""
        name, value = key_map[provider]
        if value is None or not value.get_secret_value().strip():
            raise ConfigError(f"{name} is not set. Add it to your .env file (see .env.example).")
        return value.get_secret_value()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached settings instance."""
    return Settings()
