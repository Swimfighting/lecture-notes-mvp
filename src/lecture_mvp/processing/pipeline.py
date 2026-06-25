import json
from pathlib import Path

from lecture_mvp.config import Settings, ensure_output_dir
from lecture_mvp.export.json_export import write_study_guide_json
from lecture_mvp.export.markdown_export import write_study_guide_markdown
from lecture_mvp.export.math_sanitize import MathValidationReport, sanitize_study_guide
from lecture_mvp.generation.study_guide import generate_study_guide
from lecture_mvp.ingestion.chunker import chunk_document
from lecture_mvp.ingestion.pdf_reader import assess_extraction_quality, extract_text_from_pdf
from lecture_mvp.models import StudyGuide


class PipelineResult:
    def __init__(
        self,
        study_guide: StudyGuide,
        extraction_quality: dict,
        chunk_count: int,
        output_dir: Path,
        math_validation: MathValidationReport,
    ) -> None:
        self.study_guide = study_guide
        self.extraction_quality = extraction_quality
        self.chunk_count = chunk_count
        self.output_dir = output_dir
        self.math_validation = math_validation


def run_pipeline(
    pdf_path: Path,
    output_dir: Path,
    *,
    num_questions: int,
    settings: Settings,
) -> PipelineResult:
    document = extract_text_from_pdf(pdf_path)
    quality = assess_extraction_quality(document)

    chunks = chunk_document(
        document,
        model=settings.openai_model,
        chunk_size_tokens=settings.chunk_size_tokens,
        chunk_overlap_tokens=settings.chunk_overlap_tokens,
    )

    study_guide = generate_study_guide(
        document=document,
        chunks=chunks,
        num_questions=num_questions,
        settings=settings,
    )

    sanitized_guide, math_validation = sanitize_study_guide(study_guide)

    output_dir = ensure_output_dir(output_dir)
    write_study_guide_json(sanitized_guide, output_dir / "study_guide.json")
    write_study_guide_markdown(
        sanitized_guide,
        output_dir / "study_guide.md",
        math_report=math_validation,
    )

    metadata = {
        "extraction_quality": quality,
        "chunk_count": len(chunks),
        "model": settings.openai_model,
        "num_questions_requested": num_questions,
        "math_validation": {
            "ok": math_validation.ok,
            "warnings": math_validation.warnings,
            "errors": math_validation.errors,
        },
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    return PipelineResult(
        study_guide=sanitized_guide,
        extraction_quality=quality,
        chunk_count=len(chunks),
        output_dir=output_dir,
        math_validation=math_validation,
    )
