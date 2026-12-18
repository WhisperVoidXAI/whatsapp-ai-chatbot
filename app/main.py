"""FastAPI application factory."""

from __future__ import annotations

import logging

from fastapi import FastAPI

from app import __version__
from app.api.routes import router
from app.config import Settings, get_settings
from app.db import make_session_factory
from app.services.conversation import ConversationService
from app.services.llm import FALLBACK_REPLY, ChatModel, Turn
from app.services.whatsapp import WhatsAppClient


class _NotConfiguredModel:
    def reply(self, history: list[Turn], message: str) -> str:
        return FALLBACK_REPLY


def create_app(
    settings: Settings | None = None,
    model: ChatModel | None = None,
    whatsapp: WhatsAppClient | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    if model is None:
        if settings.gemini_api_key:
            from app.services.llm import GeminiChatModel

            model = GeminiChatModel(settings.gemini_api_key, settings.gemini_model, settings.system_prompt)
        else:
            logging.getLogger(__name__).warning("GEMINI_API_KEY is not set; replies will be a fallback message")
            model = _NotConfiguredModel()

    if whatsapp is None and settings.whatsapp_enabled:
        whatsapp = WhatsAppClient(
            settings.whatsapp_token, settings.whatsapp_phone_id, settings.whatsapp_api_version
        )

    app = FastAPI(title="WhatsApp AI Chatbot", version=__version__)
    app.state.settings = settings
    app.state.whatsapp = whatsapp
    app.state.conversations = ConversationService(
        make_session_factory(settings.database_url), model, settings.history_window
    )
    app.include_router(router)
    return app


app = create_app()
