from pathlib import Path

import pytest
from docx import Document as DocxDocument

from src.loaders import DocumentLoadError, load_directory, load_file


def test_load_txt_and_md_set_metadata(data_dir: Path) -> None:
    docs = load_file(data_dir / "Hotel_Loyalty.md")
    assert len(docs) == 1
    assert docs[0].metadata == {"page": None, "source": "Hotel_Loyalty.md", "doc_type": "md"}
    assert "Gold tier" in docs[0].page_content


def test_load_docx_includes_paragraphs_and_tables(tmp_path: Path) -> None:
    path = tmp_path / "guide.docx"
    doc = DocxDocument()
    doc.add_paragraph("Rate parity is checked every 4 hours.")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Gold"
    table.rows[0].cells[1].text = "25 nights"
    doc.save(str(path))
    text = load_file(path)[0].page_content
    assert "Rate parity" in text and "Gold | 25 nights" in text


def test_load_pdf_keeps_page_numbers() -> None:
    pdf = Path("data/Airline_Ticketing_SOP.pdf")
    if not pdf.exists():
        pytest.skip("sample PDF not generated")
    docs = load_file(pdf)
    assert [d.metadata["page"] for d in docs] == list(range(1, len(docs) + 1))
    assert all(d.metadata["doc_type"] == "pdf" for d in docs)


@pytest.mark.parametrize(
    ("name", "content", "reason"),
    [
        ("empty.txt", b"   \n", "no extractable text"),
        ("corrupt.pdf", b"this is not a pdf", "could not read"),
        ("corrupt.docx", b"not a zip file", "could not read"),
        ("image.png", b"\x89PNG", "unsupported file type"),
    ],
)
def test_bad_files_raise_load_error(tmp_path: Path, name: str, content: bytes, reason: str) -> None:
    path = tmp_path / name
    path.write_bytes(content)
    with pytest.raises(DocumentLoadError, match=reason):
        load_file(path)


def test_load_directory_skips_bad_files_without_stopping(data_dir: Path) -> None:
    (data_dir / "empty.txt").write_text("", encoding="utf-8")
    (data_dir / "notes.csv").write_text("a,b", encoding="utf-8")
    docs, loaded, skipped = load_directory(data_dir)
    assert len(loaded) == 3 and len(docs) == 3
    assert set(skipped) == {"empty.txt", "notes.csv"}


def test_missing_directory_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_directory(tmp_path / "missing")
