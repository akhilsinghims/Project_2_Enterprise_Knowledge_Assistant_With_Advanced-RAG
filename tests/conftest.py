"""Shared offline fixtures: fake embeddings, fake LLM, keyword-overlap reranker and a temp data folder."""

import re
from pathlib import Path

import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from src.config import Settings
from src.reranker import CrossEncoderReranker

SAMPLE_TEXTS = {
    "Airline_Ticketing_SOP.txt": (
        "Airline ticket cancellation policy TKT-CXL-04. Refundable FLEX fares are cancelled free of charge. "
        "STANDARD fares pay a cancellation fee of 75 USD.\n\n"
        "Partial refunds on multi-leg itineraries: refund equals total fare minus the fare for the flown sector."
    ),
    "Hotel_Loyalty.md": "# Loyalty\nGold tier needs 25 qualifying nights. Platinum tier needs 50 nights.",
    "GDS_Guide.txt": "Error NDC-ERR-1042 means the offer expired. Re-shop instead of retrying OrderCreate.",
}


def overlap_scorer(pairs: list[tuple[str, str]]) -> list[float]:
    """Stand-in for a cross-encoder: number of shared words, minus 1 so unrelated pairs score below 0."""
    words = lambda text: set(re.findall(r"[a-z0-9]+", text.lower()))  # noqa: E731
    return [float(len(words(q) & words(p))) - 1.0 for q, p in pairs]


@pytest.fixture
def fake_embeddings() -> DeterministicFakeEmbedding:
    return DeterministicFakeEmbedding(size=32)


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    folder = tmp_path / "data"
    folder.mkdir()
    for name, text in SAMPLE_TEXTS.items():
        (folder / name).write_text(text, encoding="utf-8")
    return folder


@pytest.fixture
def settings(tmp_path: Path, data_dir: Path) -> Settings:
    return Settings(
        _env_file=None, data_dir=data_dir, vector_store_dir=tmp_path / "vector_store",
        chunk_size=200, chunk_overlap=20, rerank_top_n=2, rerank_min_score=1.0, llm_max_retries=2,
    )


@pytest.fixture
def reranker() -> CrossEncoderReranker:
    return CrossEncoderReranker("fake-model", top_n=2, min_score=1.0, scorer=overlap_scorer)


def fake_llm(*responses: str) -> FakeListChatModel:
    """A chat model that returns the given responses in order."""
    return FakeListChatModel(responses=list(responses))
