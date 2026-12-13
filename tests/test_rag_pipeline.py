import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from src.config import ConfigError, Settings
from src.ingest import IndexNotFoundError, build_index, load_chunks, load_vector_store
from src.llm import LLMError
from src.memory import ConversationMemory
from src.prompts import NOT_FOUND_MESSAGE
from src.rag_pipeline import KnowledgeAssistant, build_sources, cited_chunks
from src.retrieval import HybridRetriever
from src.schemas import RetrievedChunk
from tests.conftest import fake_llm


@pytest.fixture
def make_assistant(settings: Settings, fake_embeddings, reranker):
    build_index(settings, embeddings=fake_embeddings)
    retriever = HybridRetriever(
        load_vector_store(settings.vector_store_dir, fake_embeddings), load_chunks(settings.vector_store_dir),
        vector_top_k=3, bm25_top_k=3,
    )

    def _make(llm) -> KnowledgeAssistant:
        return KnowledgeAssistant(retriever, reranker, llm, settings)

    return _make


def test_answer_has_sources_from_chunk_metadata(make_assistant) -> None:
    assistant = make_assistant(fake_llm("STANDARD fares pay a 75 USD cancellation fee [1]."))
    memory = ConversationMemory()
    result = assistant.ask("What is the airline ticket cancellation policy fee?", memory)
    assert result.found
    assert result.sources == ["Airline_Ticketing_SOP.txt"]
    assert result.chunks and result.chunks[0].rerank_score is not None
    assert len(memory) == 1


def test_follow_up_is_condensed_before_retrieval(make_assistant) -> None:
    llm = fake_llm(
        "The fee is 75 USD [1].",
        "What are partial refunds on multi-leg itineraries for airline tickets?",
        "Refund equals total fare minus the flown sector fare [1].",
    )
    assistant = make_assistant(llm)
    memory = ConversationMemory()
    assistant.ask("What is the airline ticket cancellation policy?", memory)
    result = assistant.ask("What about partial refunds on multi-leg itineraries?", memory)
    assert result.standalone_question == "What are partial refunds on multi-leg itineraries for airline tickets?"
    assert result.sources == ["Airline_Ticketing_SOP.txt"]
    assert len(memory) == 2


def test_off_topic_question_returns_not_found_without_calling_llm(make_assistant) -> None:
    assistant = make_assistant(fake_llm())  # any LLM call would raise
    result = assistant.ask("Who won the football world cup?", ConversationMemory())
    assert not result.found
    assert result.answer == NOT_FOUND_MESSAGE
    assert result.sources == []


def test_llm_not_found_reply_has_no_sources(make_assistant) -> None:
    assistant = make_assistant(fake_llm(NOT_FOUND_MESSAGE))
    result = assistant.ask("What is the Gold tier lounge policy?", ConversationMemory())
    assert not result.found and result.sources == []


def test_empty_question_is_rejected(make_assistant) -> None:
    with pytest.raises(ValueError, match="enter a question"):
        make_assistant(fake_llm()).ask("   ", ConversationMemory())


def test_llm_failure_is_reported_and_not_saved(make_assistant) -> None:
    class DownLLM(FakeListChatModel):
        def _call(self, *args, **kwargs):  # type: ignore[override]
            raise ConnectionError("service unavailable")

    memory = ConversationMemory()
    with pytest.raises(LLMError):
        make_assistant(DownLLM(responses=["x"])).ask("ticket cancellation fee", memory)
    assert len(memory) == 0


def test_cited_chunks_and_sources() -> None:
    chunks = [
        RetrievedChunk(chunk_id="1", text="a", source="A.pdf", page=2),
        RetrievedChunk(chunk_id="2", text="b", source="B.md"),
        RetrievedChunk(chunk_id="3", text="c", source="A.pdf", page=2),
    ]
    assert [c.chunk_id for c in cited_chunks("Fact [2][3].", chunks)] == ["2", "3"]
    assert cited_chunks("No markers", chunks) == chunks
    assert build_sources(chunks) == ["A.pdf (p. 2)", "B.md"]


def test_from_settings_requires_index(settings: Settings) -> None:
    with pytest.raises(IndexNotFoundError):
        KnowledgeAssistant.from_settings(settings)


def test_from_settings_rejects_embedding_model_mismatch(settings: Settings, fake_embeddings) -> None:
    build_index(settings, embeddings=fake_embeddings)
    other = settings.model_copy(update={"embedding_model": "another-model"})
    with pytest.raises(ConfigError, match="Re-run"):
        KnowledgeAssistant.from_settings(other)
