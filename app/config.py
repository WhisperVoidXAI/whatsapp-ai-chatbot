"""Settings loaded from environment variables (and an optional .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_PROMPT = Path(__file__).parent / "prompts" / "system.txt"


@dataclass(frozen=True)
class Settings:
    database_url: str = "sqlite:///./chatbot.db"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    system_prompt_path: Path = DEFAULT_PROMPT
    history_window: int = 10
    max_message_length: int = 4000

    whatsapp_token: str | None = None
    whatsapp_phone_id: str | None = None
    whatsapp_verify_token: str | None = None
    whatsapp_app_secret: str | None = None
    whatsapp_api_version: str = "v21.0"

    @property
    def system_prompt(self) -> str:
        return self.system_prompt_path.read_text(encoding="utf-8").strip()

    @property
    def whatsapp_enabled(self) -> bool:
        return bool(self.whatsapp_token and self.whatsapp_phone_id)


@lru_cache
def get_settings() -> Settings:
    load_dotenv()
    env = os.getenv
    d = Settings()
    return Settings(
        database_url=env("DATABASE_URL", d.database_url),
        gemini_api_key=env("GEMINI_API_KEY") or None,
        gemini_model=env("GEMINI_MODEL", d.gemini_model),
        system_prompt_path=Path(env("SYSTEM_PROMPT_PATH", str(d.system_prompt_path))),
        history_window=int(env("HISTORY_WINDOW", d.history_window)),
        max_message_length=int(env("MAX_MESSAGE_LENGTH", d.max_message_length)),
        whatsapp_token=env("WHATSAPP_TOKEN") or None,
        whatsapp_phone_id=env("WHATSAPP_PHONE_ID") or None,
        whatsapp_verify_token=env("WHATSAPP_VERIFY_TOKEN") or None,
        whatsapp_app_secret=env("WHATSAPP_APP_SECRET") or None,
        whatsapp_api_version=env("WHATSAPP_API_VERSION", d.whatsapp_api_version),
    )
