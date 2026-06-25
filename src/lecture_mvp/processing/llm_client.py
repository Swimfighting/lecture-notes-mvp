import json
from typing import Any

from openai import OpenAI

from lecture_mvp.config import Settings


class LLMClientError(Exception):
    """Raised when the LLM returns invalid or empty output."""


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = OpenAI(api_key=settings.openai_api_key)

    def generate_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> dict[str, Any]:
        last_error: Exception | None = None

        for attempt in range(self.settings.max_retries + 1):
            try:
                response = self.client.chat.completions.create(
                    model=self.settings.openai_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.2,
                )
                content = response.choices[0].message.content
                if not content:
                    raise LLMClientError("LLM returned empty content.")
                return json.loads(content)
            except (json.JSONDecodeError, LLMClientError, KeyError) as exc:
                last_error = exc
                continue

        raise LLMClientError("Failed to obtain valid JSON from the LLM.") from last_error
