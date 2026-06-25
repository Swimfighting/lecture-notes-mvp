"""Integration tests for the end-to-end pipeline (mocked LLM)."""

from pathlib import Path
from unittest.mock import patch

import fitz

from lecture_mvp.config import Settings
from lecture_mvp.processing.pipeline import run_pipeline


def _create_sample_pdf(path: Path) -> None:
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Definition: A metric space is a set with a distance function.")
    page = document.new_page()
    page.insert_text((72, 72), "Example: R with the usual metric is a metric space.")
    document.save(path)
    document.close()


@patch("lecture_mvp.generation.study_guide.LLMClient.generate_json")
def test_pipeline_writes_outputs(mock_generate_json, tmp_path: Path) -> None:
    mock_generate_json.return_value = {
        "title": "Metric Spaces",
        "overview": "This lecture introduces metric spaces.",
        "topics": [
            {
                "name": "Metric Spaces",
                "summary": "We define metric spaces and study their basic properties.",
                "key_concepts": [
                    {
                        "name": "Metric space",
                        "explanation": r"A set equipped with a distance function \( d(x,y) \).",
                        "page_refs": [1],
                    }
                ],
                "definitions": [
                    {
                        "term": "Metric space",
                        "definition": (
                            r"A set \( M \) with a function \( d \) satisfying non-negativity, "
                            "symmetry, and the triangle inequality."
                        ),
                        "page_refs": [1],
                    }
                ],
                "practice_questions": [
                    {
                        "question": (
                            r"On \( \mathbb{R} \) with the usual metric \( d(x,y)=|x-y| \), "
                            "show that the triangle inequality holds."
                        ),
                        "difficulty": "medium",
                        "hint": "Use the definition directly.",
                    }
                ],
            }
        ],
    }

    pdf_path = tmp_path / "metric_spaces.pdf"
    output_dir = tmp_path / "output"
    _create_sample_pdf(pdf_path)

    settings = Settings(
        openai_api_key="test-key",
        openai_model="gpt-4o-mini",
        chunk_size_tokens=4000,
        chunk_overlap_tokens=200,
        max_retries=1,
    )

    result = run_pipeline(
        pdf_path=pdf_path,
        output_dir=output_dir,
        num_questions=5,
        settings=settings,
    )

    assert (output_dir / "study_guide.json").exists()
    assert (output_dir / "study_guide.md").exists()
    assert result.study_guide.title == "Metric Spaces"
    assert "# Topic 1: Metric Spaces" in (output_dir / "study_guide.md").read_text(encoding="utf-8")
