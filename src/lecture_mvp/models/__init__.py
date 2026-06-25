from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field


class Page(BaseModel):
    number: int
    text: str


class ExtractedDocument(BaseModel):
    source_file: str
    title: str
    pages: list[Page]
    total_pages: int

    @property
    def full_text(self) -> str:
        return "\n\n".join(
            f"[Page {page.number}]\n{page.text.strip()}"
            for page in self.pages
            if page.text.strip()
        )


class Chunk(BaseModel):
    index: int
    text: str
    page_refs: list[int] = Field(default_factory=list)


class Concept(BaseModel):
    name: str
    explanation: str
    page_refs: list[int] = Field(default_factory=list)


class Definition(BaseModel):
    term: str
    definition: str
    page_refs: list[int] = Field(default_factory=list)


class PracticeQuestion(BaseModel):
    question: str
    difficulty: Literal["easy", "medium", "hard"]
    hint: str | None = None


class TopicSection(BaseModel):
    name: str
    summary: str
    key_concepts: list[Concept]
    definitions: list[Definition]
    practice_questions: list[PracticeQuestion]


class StudyGuide(BaseModel):
    title: str
    overview: str
    topics: list[TopicSection] = Field(min_length=1)
    source_file: str
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
