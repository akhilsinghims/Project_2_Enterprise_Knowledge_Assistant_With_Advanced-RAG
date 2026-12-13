from src.reranker import CrossEncoderReranker, select_top
from src.schemas import RetrievedChunk


def chunk(chunk_id: str, text: str) -> RetrievedChunk:
    return RetrievedChunk(chunk_id=chunk_id, text=text, source=f"{chunk_id}.txt")


def test_select_top_sorts_filters_and_limits() -> None:
    chunks = [chunk("a", "x"), chunk("b", "y"), chunk("c", "z"), chunk("d", "w")]
    kept = select_top(chunks, [0.5, 3.0, -2.0, 1.0], top_n=2, min_score=0.0)
    assert [c.chunk_id for c in kept] == ["b", "d"]
    assert kept[0].rerank_score == 3.0
    assert chunks[1].rerank_score is None  # originals are not modified


def test_rerank_changes_order_by_relevance(reranker: CrossEncoderReranker) -> None:
    candidates = [chunk("loyalty", "Gold tier needs 25 nights"), chunk("cancel", "ticket cancellation fee policy")]
    final = reranker.rerank("ticket cancellation fee", candidates)
    assert [c.chunk_id for c in final] == ["cancel"]


def test_rerank_returns_empty_when_nothing_is_relevant(reranker: CrossEncoderReranker) -> None:
    assert reranker.rerank("capital of France", [chunk("a", "baggage allowance 23 kg")]) == []
    assert reranker.rerank("anything", []) == []
