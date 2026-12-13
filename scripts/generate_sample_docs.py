"""Build the sample PDF and DOCX knowledge documents in data/ from scripts/sample_content.py.

Usage: python scripts/generate_sample_docs.py [output_dir]
Requires the dev dependencies (reportlab, python-docx).
"""

import sys
from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

sys.path.insert(0, str(Path(__file__).parent))
from sample_content import DISCLAIMER, DOCUMENTS  # noqa: E402

PAGEBREAK = "PAGEBREAK:"


def build_pdf(path: Path, spec: dict) -> None:
    """Write one PDF with a page break wherever a section heading requests it."""
    styles = getSampleStyleSheet()
    story = [Paragraph(spec["title"], styles["Title"]), Paragraph(f"<i>{DISCLAIMER}</i>", styles["Normal"]),
             Paragraph(spec["meta"], styles["Normal"]), Spacer(1, 12)]
    for heading, paragraphs in spec["sections"]:
        if heading.startswith(PAGEBREAK):
            story.append(PageBreak())
            heading = heading[len(PAGEBREAK):]
        story.append(Paragraph(heading, styles["Heading2"]))
        story.extend(Paragraph(text, styles["BodyText"]) for text in paragraphs)
    SimpleDocTemplate(str(path), pagesize=A4, title=spec["title"]).build(story)


def build_docx(path: Path, spec: dict) -> None:
    """Write one Word document with headings and paragraphs."""
    doc = Document()
    doc.add_heading(spec["title"], level=0)
    doc.add_paragraph().add_run(DISCLAIMER).italic = True
    doc.add_paragraph(spec["meta"])
    for heading, paragraphs in spec["sections"]:
        doc.add_heading(heading.removeprefix(PAGEBREAK), level=1)
        for text in paragraphs:
            doc.add_paragraph(text)
    doc.save(str(path))


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, spec in DOCUMENTS.items():
        target = out_dir / name
        (build_pdf if name.endswith(".pdf") else build_docx)(target, spec)
        sys.stdout.write(f"wrote {target}\n")


if __name__ == "__main__":
    main()
