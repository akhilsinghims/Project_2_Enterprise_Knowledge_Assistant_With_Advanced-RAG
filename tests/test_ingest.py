import pytest

from src.config import Settings
from src.ingest import IndexNotFoundError, build_index, load_chunks, load_vector_store, read_manifest
from src.loaders import load_directory
from src.ingest import split_documents


def test_split_documents_assigns_unique_chunk_ids(settings: Settings) -> None:
    docs, _, _ = load_directory(settings.data_dir)
    chunks = split_documents(docs, chunk_size=80, chunk_overlap=10)
    ids = [c.metadata["chunk_id"] for c in chunks]
    assert len(chunks) > len(docs)
    assert len(ids) == len(set(ids))
    assert all({"source", "page", "doc_type", "chunk_id"} <= c.metadata.keys() for c in chunks)


def test_build_index_persists_vector_store_and_bm25_corpus(settings: Settings, fake_embeddings) -> None:
    (settings.data_dir / "broken.pdf").write_bytes(b"not a pdf")
    report = build_index(settings, embeddings=fake_embeddings)

    assert sorted(report.loaded) == ["Airline_Ticketing_SOP.txt", "GDS_Guide.txt", "Hotel_Loyalty.md"]
    assert "broken.pdf" in report.skipped
    manifest = read_manifest(settings.vector_store_dir)
    assert manifest["chunk_count"] == report.chunk_count
    assert manifest["embedding_model"] == settings.embedding_model

    chunks = load_chunks(settings.vector_store_dir)
    store = load_vector_store(settings.vector_store_dir, fake_embeddings)
    assert len(chunks) == report.chunk_count == store.index.ntotal
    assert {c.metadata["chunk_id"] for c in chunks} == {d.metadata["chunk_id"] for d in store.docstore._dict.values()}


def test_rebuild_replaces_previous_index(settings: Settings, fake_embeddings) -> None:
    build_index(settings, embeddings=fake_embeddings)
    (settings.data_dir / "GDS_Guide.txt").unlink()
    report = build_index(settings, embeddings=fake_embeddings)
    sources = {c.metadata["source"] for c in load_chunks(settings.vector_store_dir)}
    assert "GDS_Guide.txt" not in sources
    assert len(report.loaded) == 2


def test_build_index_with_no_readable_documents_fails(settings: Settings, fake_embeddings) -> None:
    for path in settings.data_dir.iterdir():
        path.unlink()
    with pytest.raises(ValueError, match="No readable documents"):
        build_index(settings, embeddings=fake_embeddings)


def test_read_manifest_without_index_raises(settings: Settings) -> None:
    with pytest.raises(IndexNotFoundError, match="python -m src.ingest"):
        read_manifest(settings.vector_store_dir)
