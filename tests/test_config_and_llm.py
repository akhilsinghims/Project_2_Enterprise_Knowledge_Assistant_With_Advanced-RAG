import pytest
from pydantic import ValidationError

from src.config import ConfigError, Settings
from src.llm import call_with_retry, get_chat_model, is_transient_error


def test_defaults_fill_provider_models() -> None:
    settings = Settings(_env_file=None, llm_provider="openai", embedding_provider="huggingface")
    assert settings.llm_model == "gpt-4o-mini"
    assert settings.embedding_model == "sentence-transformers/all-MiniLM-L6-v2"


def test_invalid_provider_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, llm_provider="unknown")


def test_overlap_must_be_smaller_than_chunk_size() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, chunk_size=100, chunk_overlap=100)


def test_missing_api_key_gives_clear_error(monkeypatch) -> None:
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    settings = Settings(_env_file=None, llm_provider="gemini", google_api_key=None)
    with pytest.raises(ConfigError, match="GOOGLE_API_KEY is not set"):
        get_chat_model(settings)


def test_transient_error_detection() -> None:
    assert is_transient_error(TimeoutError())
    assert is_transient_error(RuntimeError("429 Resource exhausted"))
    assert not is_transient_error(ValueError("invalid argument"))
    assert not is_transient_error(RuntimeError("401 unauthorized"))


def test_call_with_retry_retries_only_transient_errors() -> None:
    calls = []

    def flaky() -> str:
        calls.append(1)
        if len(calls) < 2:
            raise ConnectionError("connection reset")
        return "ok"

    assert call_with_retry(flaky, max_attempts=3, wait_seconds=0) == "ok"
    assert len(calls) == 2

    calls.clear()

    def bad_request() -> str:
        calls.append(1)
        raise ValueError("bad request")

    with pytest.raises(ValueError):
        call_with_retry(bad_request, max_attempts=3, wait_seconds=0)
    assert len(calls) == 1
