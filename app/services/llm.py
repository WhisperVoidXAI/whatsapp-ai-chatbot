"""Chat model clients. Gemini is the default; anything with ``reply(...)`` works."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Protocol

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

FALLBACK_REPLY = "عذرًا، الخدمة مشغولة حاليًا. حاول مرة أخرى بعد قليل. 🙏"


@dataclass(frozen=True)
class Turn:
    role: str  # "user" | "assistant"
    content: str


class ChatModel(Protocol):
    def reply(self, history: list[Turn], message: str) -> str: ...


class _Transient(Exception):
    pass


class GeminiChatModel:
    def __init__(self, api_key: str, model: str, system_prompt: str) -> None:
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._system_prompt = system_prompt

    def _contents(self, history: list[Turn], message: str):
        from google.genai import types

        contents = [
            types.Content(role="model" if t.role == "assistant" else "user", parts=[types.Part(text=t.content)])
            for t in history
        ]
        contents.append(types.Content(role="user", parts=[types.Part(text=message)]))
        return contents

    @retry(
        retry=retry_if_exception_type(_Transient),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, max=8),
        reraise=True,
    )
    def _generate(self, history: list[Turn], message: str) -> str:
        from google.genai import errors, types

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=self._contents(history, message),
                config=types.GenerateContentConfig(system_instruction=self._system_prompt, temperature=0.6),
            )
        except errors.ServerError as exc:
            raise _Transient(str(exc)) from exc
        except errors.ClientError as exc:
            if exc.code == 429:
                raise _Transient(str(exc)) from exc
            raise
        return (response.text or "").strip()

    def reply(self, history: list[Turn], message: str) -> str:
        try:
            return self._generate(history, message) or FALLBACK_REPLY
        except Exception:
            logger.exception("Gemini call failed")
            return FALLBACK_REPLY
