from pathlib import Path

import fitz

from lecture_mvp.models import ExtractedDocument, Page


class PDFExtractionError(Exception):
    """Raised when a PDF cannot be read or yields no usable text."""


def extract_text_from_pdf(pdf_path: Path) -> ExtractedDocument:
    if not pdf_path.exists():
        raise PDFExtractionError(f"PDF not found: {pdf_path}")

    try:
        document = fitz.open(pdf_path)
    except Exception as exc:
        raise PDFExtractionError(f"Failed to open PDF: {pdf_path}") from exc

    pages: list[Page] = []
    for index in range(document.page_count):
        page = document.load_page(index)
        text = page.get_text("text").strip()
        pages.append(Page(number=index + 1, text=text))

    document.close()

    non_empty_pages = [page for page in pages if page.text]
    if not non_empty_pages:
        raise PDFExtractionError(
            f"No extractable text found in {pdf_path.name}. "
            "The PDF may be scanned or image-based."
        )

    title = pdf_path.stem.replace("_", " ").replace("-", " ").title()

    return ExtractedDocument(
        source_file=str(pdf_path.resolve()),
        title=title,
        pages=pages,
        total_pages=len(pages),
    )


def assess_extraction_quality(document: ExtractedDocument) -> dict[str, float | str]:
    """Return simple heuristics to flag low-quality text extraction."""
    all_text = document.full_text
    if not all_text:
        return {"status": "poor", "char_count": 0, "non_alpha_ratio": 1.0}

    alpha_count = sum(char.isalnum() or char.isspace() for char in all_text)
    non_alpha_ratio = 1 - (alpha_count / len(all_text))

    status = "good"
    if len(all_text) < 500:
        status = "poor"
    elif non_alpha_ratio > 0.35:
        status = "warning"

    return {
        "status": status,
        "char_count": float(len(all_text)),
        "non_alpha_ratio": round(non_alpha_ratio, 3),
    }
