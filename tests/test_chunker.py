"""Tests for document chunking."""

from lecture_mvp.ingestion.chunker import chunk_document
from lecture_mvp.models import ExtractedDocument, Page


def test_single_chunk_for_short_document() -> None:
    document = ExtractedDocument(
        source_file="sample.pdf",
        title="Sample Lecture",
        pages=[
            Page(number=1, text="Definition: A group is a set with an operation."),
            Page(number=2, text="Example: integers under addition form a group."),
        ],
        total_pages=2,
    )

    chunks = chunk_document(
        document,
        model="gpt-4o-mini",
        chunk_size_tokens=4000,
        chunk_overlap_tokens=200,
    )

    assert len(chunks) == 1
    assert chunks[0].page_refs == [1, 2]
