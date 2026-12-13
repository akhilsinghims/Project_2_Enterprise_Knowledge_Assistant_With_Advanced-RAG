"""Load .pdf, .docx, .txt and .md files into LangChain Documents with per-file error handling."""

import logging
from pathlib import Path

from docx import Document as DocxDocument
from langchain_core.documents import Document
from pypdf import PdfReader

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt", ".md")


class DocumentLoadError(Exception):
    """Raised when a file cannot be read or contains no text."""


def _load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(str(path))
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(Document(page_content=text, metadata={"page": number}))
    return pages


def _load_docx(path: Path) -> list[Document]:
    doc = DocxDocument(str(path))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    text = "\n".join(parts).strip()
    return [Document(page_content=text, metadata={"page": None})] if text else []


def _load_text(path: Path) -> list[Document]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="latin-1")
    text = text.strip()
    return [Document(page_content=text, metadata={"page": None})] if text else []


_LOADERS = {".pdf": _load_pdf, ".docx": _load_docx, ".txt": _load_text, ".md": _load_text}


def load_file(path: Path) -> list[Document]:
    """Load one file. Each returned Document carries `source`, `page` and `doc_type` metadata."""
    extension = path.suffix.lower()
    if extension not in _LOADERS:
        raise DocumentLoadError(f"unsupported file type '{extension}'")
    try:
        documents = _LOADERS[extension](path)
    except Exception as exc:  # any parser failure means the file is unreadable
        raise DocumentLoadError(f"could not read file: {exc}") from exc
    if not documents:
        raise DocumentLoadError("file contains no extractable text")
    for document in documents:
        document.metadata.update({"source": path.name, "doc_type": extension.lstrip(".")})
    return documents


def load_directory(directory: Path) -> tuple[list[Document], list[str], dict[str, str]]:
    """Load every file in a folder. Returns (documents, loaded file names, {skipped file: reason})."""
    if not directory.is_dir():
        raise FileNotFoundError(f"Data folder not found: {directory}")
    documents: list[Document] = []
    loaded: list[str] = []
    skipped: dict[str, str] = {}
    for path in sorted(p for p in directory.iterdir() if p.is_file() and not p.name.startswith(".")):
        try:
            file_documents = load_file(path)
        except DocumentLoadError as exc:
            skipped[path.name] = str(exc)
            logger.warning("SKIPPED %s: %s", path.name, exc)
            continue
        documents.extend(file_documents)
        loaded.append(path.name)
        logger.info("LOADED  %s (%d section%s)", path.name, len(file_documents), "" if len(file_documents) == 1 else "s")
    return documents, loaded, skipped
