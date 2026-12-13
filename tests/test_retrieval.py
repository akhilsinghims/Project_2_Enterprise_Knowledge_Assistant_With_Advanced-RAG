import pytest
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from src.retrieval import BM25, VECTOR, HybridRetriever, reciprocal_rank_fusion, tokenize


def doc(chunk_id: str, text: str = "text") -> Document:
    return Document(page_content=text, metadata={"chunk_id": chunk_id, "source": f"{chunk_id}.txt", "page": None})


def test_tokenize_splits_codes_and_drops_stopwords() -> None:
    assert tokenize("What does NDC-ERR-1042 mean?") == ["ndc", "err", "1042", "mean"]


def test_rrf_rewards_documents_found_by_both_retrievers() -> None:
    fused = reciprocal_rank_fusion(
        {VECTOR: [doc("a"), doc("b"), doc("c")], BM25: [doc("c"), doc("d")]}, weights={}, k=60
    )
    assert [c.chunk_id for c in fused][0] == "c"
    assert fused[0].retrievers == [VECTOR, BM25]
    assert fused[0].fusion_score == pytest.approx(1 / 63 + 1 / 61)


def test_rrf_deduplicates_and_respects_weights() -> None:
    fused = reciprocal_rank_fusion({VECTOR: [doc("a")], BM25: [doc("b")]}, weights={VECTOR: 1.0, BM25: 2.0}, k=60)
    assert [c.chunk_id for c in fused] == ["b", "a"]
    duplicated = reciprocal_rank_fusion({VECTOR: [doc("a"), doc("a")]}, weights={}, k=60)
    assert len(duplicated) == 1 and duplicated[0].fusion_score == pytest.approx(1 / 61)


def test_rrf_handles_empty_lists() -> None:
    assert reciprocal_rank_fusion({VECTOR: [], BM25: []}, weights={}) == []


@pytest.fixture
def retriever(fake_embeddings) -> HybridRetriever:
    chunks = [
        doc("cancel", "Airline ticket cancellation policy TKT-CXL-04 with a 75 USD fee."),
        doc("ndc", "Error NDC-ERR-1042 means the NDC offer expired."),
        doc("loyalty", "Gold tier needs 25 qualifying nights."),
    ]
    store = FAISS.from_documents(chunks, fake_embeddings)
    return HybridRetriever(store, chunks, vector_top_k=2, bm25_top_k=2)


def test_bm25_finds_exact_code(retriever: HybridRetriever) -> None:
    hits = retriever.bm25_search("NDC-ERR-1042")
    assert [h.metadata["chunk_id"] for h in hits] == ["ndc"]


def test_bm25_returns_nothing_for_unknown_terms(retriever: HybridRetriever) -> None:
    assert retriever.bm25_search("capital of France") == []
    assert retriever.bm25_search("the of and") == []


def test_retrieve_merges_vector_and_bm25(retriever: HybridRetriever) -> None:
    candidates = retriever.retrieve("TKT-CXL-04 cancellation fee")
    ids = [c.chunk_id for c in candidates]
    assert "cancel" in ids
    assert len(ids) == len(set(ids)) <= 4
    cancel = next(c for c in candidates if c.chunk_id == "cancel")
    assert BM25 in cancel.retrievers


def test_empty_corpus_is_rejected(fake_embeddings) -> None:
    store = FAISS.from_documents([doc("x")], fake_embeddings)
    with pytest.raises(ValueError):
        HybridRetriever(store, [])
