"""Hybrid retrieval: FAISS vector search plus BM25 keyword search, merged with Reciprocal Rank Fusion."""

import logging
import re

from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from src.schemas import RetrievedChunk

logger = logging.getLogger(__name__)

VECTOR = "vector"
BM25 = "bm25"

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    "a an and are as at be by can do does for from how i in is it of on or our the this to was we what when "
    "where which who why will with you your about".split()
)


def tokenize(text: str) -> list[str]:
    """Lowercase word tokens for BM25. Codes such as 'NDC-ERR-1042' become 'ndc', 'err', '1042'."""
    return [token for token in _TOKEN_PATTERN.findall(text.lower()) if token not in _STOPWORDS]


def reciprocal_rank_fusion(
    ranked_lists: dict[str, list[Document]], weights: dict[str, float], k: int = 60
) -> list[RetrievedChunk]:
    """Merge ranked result lists with weighted Reciprocal Rank Fusion.

    Each document scores sum(weight / (k + rank)) over the lists it appears in (rank starts at 1).
    Documents are de-duplicated by `chunk_id`, and the result is sorted by fused score, best first.
    """
    fused: dict[str, RetrievedChunk] = {}
    for name, documents in ranked_lists.items():
        weight = weights.get(name, 1.0)
        for rank, document in enumerate(documents, start=1):
            chunk_id = document.metadata["chunk_id"]
            chunk = fused.get(chunk_id)
            if chunk is None:
                chunk = RetrievedChunk(
                    chunk_id=chunk_id, text=document.page_content,
                    source=document.metadata.get("source", "unknown"), page=document.metadata.get("page"),
                )
                fused[chunk_id] = chunk
            if name not in chunk.retrievers:
                chunk.fusion_score += weight / (k + rank)
                chunk.retrievers.append(name)
    return sorted(fused.values(), key=lambda c: c.fusion_score, reverse=True)


class HybridRetriever:
    """Runs vector and BM25 retrieval over the same chunk corpus and fuses the results."""

    def __init__(
        self, vector_store: FAISS, chunks: list[Document], vector_top_k: int = 10, bm25_top_k: int = 10,
        vector_weight: float = 1.0, bm25_weight: float = 1.0, rrf_k: int = 60,
    ) -> None:
        if not chunks:
            raise ValueError("Cannot build a retriever from an empty chunk corpus")
        self.vector_store = vector_store
        self.vector_top_k = vector_top_k
        self.bm25 = BM25Retriever.from_documents(chunks, k=bm25_top_k, preprocess_func=tokenize)
        self.weights = {VECTOR: vector_weight, BM25: bm25_weight}
        self.rrf_k = rrf_k

    def vector_search(self, query: str) -> list[Document]:
        """Semantic search in FAISS."""
        return self.vector_store.similarity_search(query, k=self.vector_top_k)

    def bm25_search(self, query: str) -> list[Document]:
        """Keyword search with BM25, keeping only chunks that share at least one term with the query."""
        tokens = tokenize(query)
        if not tokens:
            return []
        scores = self.bm25.vectorizer.get_scores(tokens)
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [self.bm25.docs[i] for i in ranked[: self.bm25.k] if scores[i] > 0]

    def retrieve(self, query: str) -> list[RetrievedChunk]:
        """Return the fused candidate set for the reranker."""
        vector_hits = self.vector_search(query)
        bm25_hits = self.bm25_search(query)
        candidates = reciprocal_rank_fusion({VECTOR: vector_hits, BM25: bm25_hits}, self.weights, self.rrf_k)
        overlap = sum(1 for c in candidates if len(c.retrievers) == 2)
        logger.info(
            "Hybrid retrieval: vector=%d bm25=%d fused=%d (in both=%d)",
            len(vector_hits), len(bm25_hits), len(candidates), overlap,
        )
        return candidates
