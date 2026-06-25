from pathlib import Path

from lecture_mvp.export.math_sanitize import MathValidationReport, sanitize_study_guide
from lecture_mvp.models import StudyGuide, TopicSection


def write_study_guide_markdown(
    study_guide: StudyGuide,
    output_path: Path,
    *,
    math_report: MathValidationReport | None = None,
) -> Path:
    if math_report is None:
        study_guide, report = sanitize_study_guide(study_guide)
    else:
        report = math_report

    sanitized_guide = study_guide

    lines: list[str] = [
        "---",
        f'title: "{_escape_yaml(sanitized_guide.title)}"',
        "output:",
        "  pdf_document:",
        "    latex_engine: xelatex",
        "header-includes:",
        "  - \\usepackage{amsmath}",
        "  - \\usepackage{amssymb}",
        "  - \\usepackage{amsfonts}",
        "---",
        "",
        f"# {sanitized_guide.title}",
        "",
        f"*Generated from:* `{sanitized_guide.source_file}`",
        f"*Generated at:* {sanitized_guide.generated_at.isoformat()}Z",
        "",
        "## Overview",
        "",
        sanitized_guide.overview,
        "",
    ]

    for index, topic in enumerate(sanitized_guide.topics, start=1):
        lines.extend(_render_topic(index, topic))

    output_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return output_path


def _escape_yaml(value: str) -> str:
    return value.replace('"', '\\"')


def _render_topic(index: int, topic: TopicSection) -> list[str]:
    lines: list[str] = [
        f"# Topic {index}: {topic.name}",
        "",
        "## Summary",
        "",
        topic.summary,
        "",
        "## Key Concepts",
        "",
    ]

    for concept in topic.key_concepts:
        pages = ", ".join(str(page) for page in concept.page_refs) or "n/a"
        lines.extend(
            [
                f"### {concept.name}",
                "",
                concept.explanation,
                "",
                f"*Pages:* {pages}",
                "",
            ]
        )

    lines.extend(["## Definitions", ""])

    for definition in topic.definitions:
        pages = ", ".join(str(page) for page in definition.page_refs) or "n/a"
        lines.extend(
            [
                f"### {definition.term}",
                "",
                definition.definition,
                "",
                f"*Pages:* {pages}",
                "",
            ]
        )

    lines.extend(["## Practice Questions", ""])

    for question_index, question in enumerate(topic.practice_questions, start=1):
        lines.extend(
            [
                f"### Question {question_index} ({question.difficulty})",
                "",
                question.question,
                "",
            ]
        )
        if question.hint:
            lines.extend([f"*Hint:* {question.hint}", ""])

    return lines
