"""RAG orchestration: question -> standalone question -> hybrid retrieval -> reranking -> grounded answer."""

import logging
import re

from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser

from src.config import ConfigError, Settings
from src.ingest import load_chunks, load_vector_store, read_manifest
from src.llm import LLMError, call_with_retry, get_chat_model, get_embeddings
from src.memory import ConversationMemory, condense_question
from src.prompts import ANSWER_PROMPT, NOT_FOUND_MESSAGE, format_context
from src.reranker import CrossEncoderReranker
from src.retrieval import HybridRetriever
from src.schemas import AnswerResult, RetrievedChunk

logger = logging.getLogger(__name__)

_CITATION_PATTERN = re.compile(r"\[(\d+)\]")
_NOT_FOUND_KEY = "could not find this information"


def cited_chunks(answer: str, chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    """Return the chunks referenced by [n] markers in the answer, or all chunks if none are marked."""
    numbers = {int(n) for n in _CITATION_PATTERN.findall(answer)}
    cited = [chunk for i, chunk in enumerate(chunks, start=1) if i in numbers]
    return cited or chunks


def build_sources(chunks: list[RetrievedChunk]) -> list[str]:
    """De-duplicated citations from chunk metadata, in first-seen order."""
    return list(dict.fromkeys(chunk.citation for chunk in chunks))


def is_not_found(answer: str) -> bool:
    """True when the LLM gave the fixed 'not found' reply."""
    return _NOT_FOUND_KEY in answer.lower()


class KnowledgeAssistant:
    """Answers questions from the indexed knowledge base, with memory supplied per conversation."""

    def __init__(self, retriever: HybridRetriever, reranker: CrossEncoderReranker, llm: BaseChatModel, settings: Settings) -> None:
        self.retriever = retriever
        self.reranker = reranker
        self.llm = llm
        self.settings = settings
        self._answer_chain = ANSWER_PROMPT | llm | StrOutputParser()

    @classmethod
    def from_settings(cls, settings: Settings) -> "KnowledgeAssistant":
        """Load the persisted index and build all components from configuration."""
        manifest = read_manifest(settings.vector_store_dir)
        indexed = (manifest["embedding_provider"], manifest["embedding_model"])
        if indexed != (settings.embedding_provider, settings.embedding_model):
            raise ConfigError(
                f"The index was built with {indexed[0]}/{indexed[1]} but the app is configured for "
                f"{settings.embedding_provider}/{settings.embedding_model}. Re-run: python -m src.ingest"
            )
        llm = get_chat_model(settings)
        embeddings = get_embeddings(settings)
        retriever = HybridRetriever(
            load_vector_store(settings.vector_store_dir, embeddings), load_chunks(settings.vector_store_dir),
            vector_top_k=settings.vector_top_k, bm25_top_k=settings.bm25_top_k,
            vector_weight=settings.vector_weight, bm25_weight=settings.bm25_weight, rrf_k=settings.rrf_k,
        )
        reranker = CrossEncoderReranker(settings.reranker_model, settings.rerank_top_n, settings.rerank_min_score)
        return cls(retriever, reranker, llm, settings)

    def ask(self, question: str, memory: ConversationMemory) -> AnswerResult:
        """Answer one user turn and record it in `memory`. Raises LLMError if generation fails."""
        question = question.strip()
        if not question:
            raise ValueError("Please enter a question.")
        history = memory.recent_messages()
        standalone = condense_question(self.llm, history, question, self.settings.llm_max_retries)

        candidates = self.retriever.retrieve(standalone)
        final_chunks = self.reranker.rerank(standalone, candidates)
        if not final_chunks:
            logger.info("No chunk passed the relevance threshold; returning not-found answer")
            result = AnswerResult(question=question, standalone_question=standalone, answer=NOT_FOUND_MESSAGE, found=False)
            memory.add_turn(question, result.answer)
            return result

        inputs = {"chat_history": history, "context": format_context(final_chunks), "question": standalone}
        try:
            answer = call_with_retry(lambda: self._answer_chain.invoke(inputs), self.settings.llm_max_retries).strip()
        except Exception as exc:
            logger.error("Answer generation failed: %s", exc)
            raise LLMError(f"The language model could not generate an answer: {exc}") from exc

        if is_not_found(answer):
            result = AnswerResult(
                question=question, standalone_question=standalone, answer=NOT_FOUND_MESSAGE, chunks=final_chunks, found=False
            )
        else:
            result = AnswerResult(
                question=question, standalone_question=standalone, answer=answer,
                sources=build_sources(cited_chunks(answer, final_chunks)), chunks=final_chunks,
            )
        memory.add_turn(question, result.answer)
        logger.info("Answered (found=%s, sources=%s)", result.found, result.sources)
        return result
