import json

from lecture_mvp.config import Settings
from lecture_mvp.models import Chunk, ExtractedDocument, StudyGuide
from lecture_mvp.processing.llm_client import LLMClient
from lecture_mvp.processing.prompts import (
    MERGE_CHUNKS_PROMPT,
    STUDY_GUIDE_JSON_SCHEMA,
    STUDY_GUIDE_USER_PROMPT,
    SYSTEM_PROMPT,
)


def generate_study_guide(
    *,
    document: ExtractedDocument,
    chunks: list[Chunk],
    num_questions: int,
    settings: Settings,
) -> StudyGuide:
    client = LLMClient(settings)
    schema = STUDY_GUIDE_JSON_SCHEMA

    if len(chunks) == 1:
        payload = client.generate_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=STUDY_GUIDE_USER_PROMPT.format(
                title=document.title,
                num_questions=num_questions,
                schema=schema,
                notes=chunks[0].text,
            ),
        )
    else:
        partial_guides: list[dict] = []
        per_chunk_questions = max(3, num_questions // len(chunks))

        for chunk in chunks:
            partial = client.generate_json(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=STUDY_GUIDE_USER_PROMPT.format(
                    title=f"{document.title} (part {chunk.index + 1})",
                    num_questions=per_chunk_questions,
                    schema=schema,
                    notes=chunk.text,
                ),
            )
            partial_guides.append(partial)

        payload = client.generate_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=MERGE_CHUNKS_PROMPT.format(
                num_questions=num_questions,
                schema=schema,
                partial_guides=json.dumps(partial_guides, indent=2),
            ),
        )

    study_guide = StudyGuide.model_validate(
        {
            **payload,
            "source_file": document.source_file,
        }
    )
    return study_guide
