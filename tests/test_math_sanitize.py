"""Tests for R Markdown / xelatex-safe LaTeX sanitization."""

from pathlib import Path

from lecture_mvp.export.markdown_export import write_study_guide_markdown
from lecture_mvp.export.math_sanitize import sanitize_study_guide, sanitize_text
from lecture_mvp.models import StudyGuide


def test_wraps_bare_mathbb_in_inline_delimiters() -> None:
    text = r"The state space is \mathbb{R}."
    sanitized, report = sanitize_text(text)

    assert sanitized == r"The state space is \(\mathbb{R}\)."
    assert report.ok


def test_converts_dollar_delimiters_to_latex_form() -> None:
    text = r"Let $X_n=i$ and $$\sum_{k=0}^{\infty} p_k$$."
    sanitized, report = sanitize_text(text)

    assert r"\(X_n=i\)" in sanitized
    assert r"\[" in sanitized
    assert r"\sum_{k=0}^{\infty} p_k" in sanitized
    assert "$" not in sanitized
    assert report.ok


def test_fixes_invalid_matrix_row_separator() -> None:
    text = (
        "\\[\n"
        "P =\n"
        "\\begin{pmatrix}\n"
        "0.2 & 0.8 \\\n"
        "0.5 & 0.5\n"
        "\\end{pmatrix}\n"
        "\\]"
    )
    sanitized, report = sanitize_text(text)

    assert "0.8 \\\\" in sanitized
    assert report.ok


def test_wraps_bare_pmatrix_in_display_math() -> None:
    text = r"The matrix is \begin{pmatrix}1 & 0 \\ 0 & 1\end{pmatrix}."
    sanitized, report = sanitize_text(text)

    assert r"\[\n\begin{pmatrix}" in sanitized or r"\[\begin{pmatrix}" in sanitized.replace("\n", "")
    assert sanitized.endswith(".")
    assert report.ok


def test_detects_unclosed_inline_delimiters() -> None:
    text = r"The probability \( P(X_{n+1}=j \mid X_n=i) is positive."
    _, report = sanitize_text(text)

    assert not report.ok
    assert any("Unbalanced inline math delimiters" in error for error in report.errors)


def test_detects_unclosed_display_delimiters() -> None:
    text = r"\[ G(s)=\sum_{k=0}^{\infty} p_k s^k"
    _, report = sanitize_text(text)

    assert not report.ok
    assert any("Unbalanced display math delimiters" in error for error in report.errors)


def test_markdown_includes_rmarkdown_yaml_and_valid_math(tmp_path: Path) -> None:
    guide = StudyGuide.model_validate(
        {
            "title": "Probability Lecture",
            "overview": r"The real line \mathbb{R} appears in many examples.",
            "topics": [
                {
                    "name": "Markov Chains",
                    "summary": r"Transition probabilities satisfy \( P(X_{n+1}=j \mid X_n=i) \).",
                    "key_concepts": [
                        {
                            "name": "Hitting probability",
                            "explanation": (
                                r"Use \( f_{ij} \) for hitting probabilities, "
                                "not expected hitting times."
                            ),
                            "page_refs": [1],
                        }
                    ],
                    "definitions": [
                        {
                            "term": "Transition matrix",
                            "definition": (
                                "\\[\n"
                                "P =\n"
                                "\\begin{pmatrix}\n"
                                "0.2 & 0.8 \\\n"
                                "0.5 & 0.5\n"
                                "\\end{pmatrix}\n"
                                "\\]"
                            ),
                            "page_refs": [1],
                        }
                    ],
                    "practice_questions": [
                        {
                            "question": r"Compute \( \mathbb{E}_i[T_j] \) for the matrix above.",
                            "difficulty": "medium",
                            "hint": None,
                        }
                    ],
                }
            ],
            "source_file": "lecture.pdf",
        }
    )

    sanitized, _ = sanitize_study_guide(guide)
    output_path = tmp_path / "study_guide.md"
    write_study_guide_markdown(sanitized, output_path)
    content = output_path.read_text(encoding="utf-8")

    assert content.startswith("---\n")
    assert "latex_engine: xelatex" in content
    assert r"\(\mathbb{R}\)" in content
    assert "0.8 \\\\" in content
    assert r"\begin{pmatrix}" in content
    assert "$" not in content
