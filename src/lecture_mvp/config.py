import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str
    chunk_size_tokens: int
    chunk_overlap_tokens: int
    max_retries: int


def get_settings() -> Settings:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
        )

    return Settings(
        openai_api_key=api_key,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        chunk_size_tokens=int(os.getenv("CHUNK_SIZE_TOKENS", "4000")),
        chunk_overlap_tokens=int(os.getenv("CHUNK_OVERLAP_TOKENS", "200")),
        max_retries=int(os.getenv("MAX_RETRIES", "2")),
    )


def ensure_output_dir(output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir
