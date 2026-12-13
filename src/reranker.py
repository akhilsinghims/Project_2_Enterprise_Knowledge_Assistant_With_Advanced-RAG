"""Cross-encoder reranking of hybrid search candidates."""

import logging
from collections.abc import Callable, Sequence

from src.schemas import RetrievedChunk

logger = logging.getLogger(__name__)

PairScorer = Callable[[list[tuple[str, str]]], Sequence[float]]


def select_top(chunks: list[RetrievedChunk], scores: Sequence[float], top_n: int, min_score: float) -> list[RetrievedChunk]:
    """Attach scores, drop chunks below `min_score`, and keep the best `top_n` in score order."""
    scored = [chunk.model_copy(update={"rerank_score": float(score)}) for chunk, score in zip(chunks, scores, strict=True)]
    kept = [chunk for chunk in scored if chunk.rerank_score >= min_score]
    kept.sort(key=lambda chunk: chunk.rerank_score, reverse=True)
    return kept[:top_n]


class CrossEncoderReranker:
    """Scores (query, passage) pairs with a cross-encoder and keeps the most relevant passages."""

    def __init__(self, model_name: str, top_n: int = 4, min_score: float = -5.0, scorer: PairScorer | None = None) -> None:
        self.model_name = model_name
        self.top_n = top_n
        self.min_score = min_score
        self._scorer = scorer

    def _score(self, pairs: list[tuple[str, str]]) -> Sequence[float]:
        if self._scorer is None:
            from sentence_transformers import CrossEncoder

            logger.info("Loading reranker model %s", self.model_name)
            self._scorer = CrossEncoder(self.model_name).predict
        return self._scorer(pairs)

    def rerank(self, query: str, candidates: list[RetrievedChunk]) -> list[RetrievedChunk]:
        """Return up to `top_n` candidates ordered by cross-encoder relevance."""
        if not candidates:
            return []
        scores = self._score([(query, chunk.text) for chunk in candidates])
        final = select_top(candidates, scores, self.top_n, self.min_score)
        logger.info(
            "Reranked %d candidates -> %d kept (top score %.2f, threshold %.2f)",
            len(candidates), len(final), max(scores), self.min_score,
        )
        return final
