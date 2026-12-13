"""Build the FAISS index and BM25 corpus from the documents in DATA_DIR.

Run with: python -m src.ingest
"""

import json
import logging
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import Settings, get_settings
from src.llm import get_embeddings
from src.loaders import load_directory
from src.logging_setup import setup_logging
from src.schemas import IngestionReport

logger = logging.getLogger(__name__)

FAISS_DIR_NAME = "faiss"
CHUNKS_FILE = "chunks.json"
MANIFEST_FILE = "manifest.json"


class IndexNotFoundError(FileNotFoundError):
    """Raised when the vector store has not been built yet."""


def split_documents(documents: list[Document], chunk_size: int, chunk_overlap: int) -> list[Document]:
    """Split documents into overlapping chunks and give each chunk a stable `chunk_id`."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap, separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = splitter.split_documents(documents)
    counters: dict[str, int] = {}
    for chunk in chunks:
        source = chunk.metadata["source"]
        counters[source] = counters.get(source, 0) + 1
        page = chunk.metadata.get("page")
        chunk.metadata["chunk_id"] = f"{source}#p{page or 0}-c{counters[source]}"
    return chunks


def build_index(settings: Settings, embeddings: Embeddings | None = None) -> IngestionReport:
    """Load, chunk and embed all documents, then replace the persisted index atomically."""
    documents, loaded, skipped = load_directory(settings.data_dir)
    if not documents:
        raise ValueError(f"No readable documents found in {settings.data_dir}")

    chunks = split_documents(documents, settings.chunk_size, settings.chunk_overlap)
    logger.info("Split %d sections into %d chunks; embedding with %s", len(documents), len(chunks), settings.embedding_model)
    embeddings = embeddings or get_embeddings(settings)
    vector_store = FAISS.from_documents(chunks, embeddings)

    target = settings.vector_store_dir
    staging = target.with_name(target.name + ".tmp")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    vector_store.save_local(str(staging / FAISS_DIR_NAME))
    corpus = [{"text": c.page_content, "metadata": c.metadata} for c in chunks]
    (staging / CHUNKS_FILE).write_text(json.dumps(corpus, indent=2, ensure_ascii=False), encoding="utf-8")
    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "embedding_provider": settings.embedding_provider,
        "embedding_model": settings.embedding_model,
        "chunk_size": settings.chunk_size,
        "chunk_overlap": settings.chunk_overlap,
        "documents": loaded,
        "chunk_count": len(chunks),
    }
    (staging / MANIFEST_FILE).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    shutil.rmtree(target, ignore_errors=True)
    staging.rename(target)

    return IngestionReport(loaded=loaded, skipped=skipped, chunk_count=len(chunks))


def read_manifest(vector_store_dir: Path) -> dict:
    """Return the index manifest, or raise IndexNotFoundError if no index has been built."""
    path = vector_store_dir / MANIFEST_FILE
    if not path.exists() or not (vector_store_dir / FAISS_DIR_NAME).exists():
        raise IndexNotFoundError(f"No index found in '{vector_store_dir}'. Run: python -m src.ingest")
    return json.loads(path.read_text(encoding="utf-8"))


def load_chunks(vector_store_dir: Path) -> list[Document]:
    """Load the chunk corpus that was indexed, for the BM25 retriever."""
    corpus = json.loads((vector_store_dir / CHUNKS_FILE).read_text(encoding="utf-8"))
    return [Document(page_content=item["text"], metadata=item["metadata"]) for item in corpus]


def load_vector_store(vector_store_dir: Path, embeddings: Embeddings) -> FAISS:
    """Load the FAISS index written by `build_index` (a local file this project created itself)."""
    return FAISS.load_local(str(vector_store_dir / FAISS_DIR_NAME), embeddings, allow_dangerous_deserialization=True)


def main() -> int:
    """Command-line entry point. Returns a process exit code."""
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("Ingesting documents from '%s' into '%s'", settings.data_dir, settings.vector_store_dir)
    try:
        report = build_index(settings)
    except Exception as exc:
        logger.error("Ingestion failed: %s", exc)
        return 1
    logger.info("Ingestion complete: %s", report.summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
