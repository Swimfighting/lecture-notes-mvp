"""Tests for PDF text extraction."""

from pathlib import Path

import pytest

from lecture_mvp.ingestion.pdf_reader import PDFExtractionError, extract_text_from_pdf


def test_extract_text_from_missing_pdf(tmp_path: Path) -> None:
    missing = tmp_path / "missing.pdf"
    with pytest.raises(PDFExtractionError):
        extract_text_from_pdf(missing)
