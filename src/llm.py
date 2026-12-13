"""Factories for the chat model and embeddings, selected by configuration, plus retry handling."""

import logging
from collections.abc import Callable
from typing import TypeVar

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from tenacity import Retrying, retry_if_exception, stop_after_attempt, wait_exponential

from src.config import ConfigError, Settings

logger = logging.getLogger(__name__)

T = TypeVar("T")

_TRANSIENT_MARKERS = (
    "429", "500", "502", "503", "504", "rate limit", "ratelimit", "resource exhausted", "resourceexhausted",
    "timeout", "timed out", "temporarily", "unavailable", "overloaded", "connection", "deadline exceeded",
)


class LLMError(RuntimeError):
    """Raised when the language model cannot produce a response."""


def get_chat_model(settings: Settings) -> BaseChatModel:
    """Create the chat model for the configured provider. Retries are handled by `call_with_retry`."""
    provider = settings.llm_provider
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.llm_model, temperature=settings.llm_temperature,
            google_api_key=settings.require_api_key("gemini"), max_retries=1,
        )
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.llm_model, temperature=settings.llm_temperature,
            api_key=settings.require_api_key("openai"), max_retries=0,
        )
    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=settings.llm_model, temperature=settings.llm_temperature, base_url=settings.ollama_base_url)
    raise ConfigError(f"Unsupported LLM_PROVIDER '{provider}'")


def get_embeddings(settings: Settings) -> Embeddings:
    """Create the embedding model for the configured provider."""
    provider = settings.embedding_provider
    if provider == "huggingface":
        from langchain_huggingface import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(model_name=settings.embedding_model, encode_kwargs={"normalize_embeddings": True})
    if provider == "openai":
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(model=settings.embedding_model, api_key=settings.require_api_key("openai"))
    if provider == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(model=settings.embedding_model, google_api_key=settings.require_api_key("gemini"))
    raise ConfigError(f"Unsupported EMBEDDING_PROVIDER '{provider}'")


def is_transient_error(exc: BaseException) -> bool:
    """Best-effort check for errors worth retrying (rate limits, timeouts, temporary outages)."""
    if isinstance(exc, (ConfigError, ValueError, TypeError)):
        return False
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True
    text = f"{type(exc).__name__} {exc}".lower()
    return any(marker in text for marker in _TRANSIENT_MARKERS)


def call_with_retry(func: Callable[[], T], max_attempts: int, wait_seconds: float = 1.0) -> T:
    """Run `func`, retrying transient failures with exponential backoff."""
    retrying = Retrying(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=wait_seconds, min=0, max=10 * max(wait_seconds, 0.001)),
        retry=retry_if_exception(is_transient_error),
        before_sleep=lambda state: logger.warning(
            "Transient LLM error (attempt %d of %d): %s", state.attempt_number, max_attempts, state.outcome.exception()
        ),
        reraise=True,
    )
    return retrying(func)
