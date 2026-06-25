import json
from pathlib import Path

from lecture_mvp.models import StudyGuide


def write_study_guide_json(study_guide: StudyGuide, output_path: Path) -> Path:
    output_path.write_text(
        study_guide.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return output_path
