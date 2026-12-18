"""HTTP endpoints: web chat API and the WhatsApp webhook."""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from app import __version__
from app.services.whatsapp import parse_webhook, verify_signature

logger = logging.getLogger(__name__)
router = APIRouter()

UNSUPPORTED_REPLY = "حاليًا أستطيع الرد على الرسائل النصية فقط ✍️"


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    reply: str


class HistoryItem(BaseModel):
    role: str
    content: str


@router.get("/health", tags=["system"])
def health(request: Request) -> dict:
    s = request.app.state.settings
    return {
        "status": "ok",
        "version": __version__,
        "llm_ready": bool(s.gemini_api_key),
        "whatsapp_ready": s.whatsapp_enabled,
    }


@router.post("/chat", response_model=ChatResponse, tags=["chat"])
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    s = request.app.state.settings
    if len(payload.message) > s.max_message_length:
        raise HTTPException(413, f"Message is too long (max {s.max_message_length} characters)")
    reply = request.app.state.conversations.handle(payload.user_id, "web", payload.message.strip())
    return ChatResponse(reply=reply or "")


@router.get("/chat/{user_id}/history", response_model=list[HistoryItem], tags=["chat"])
def chat_history(user_id: str, request: Request) -> list[HistoryItem]:
    turns = request.app.state.conversations.history(user_id, "web")
    return [HistoryItem(role=t.role, content=t.content) for t in turns]


@router.get("/whatsapp", response_class=PlainTextResponse, tags=["whatsapp"])
def verify_webhook(
    request: Request,
    mode: str | None = Query(None, alias="hub.mode"),
    token: str | None = Query(None, alias="hub.verify_token"),
    challenge: str | None = Query(None, alias="hub.challenge"),
) -> str:
    expected = request.app.state.settings.whatsapp_verify_token
    if mode == "subscribe" and expected and token == expected and challenge:
        return challenge
    raise HTTPException(403, "Verification failed")


@router.post("/whatsapp", tags=["whatsapp"])
async def receive_webhook(request: Request, background: BackgroundTasks) -> dict:
    s = request.app.state.settings
    body = await request.body()

    if s.whatsapp_app_secret and not verify_signature(
        s.whatsapp_app_secret, body, request.headers.get("X-Hub-Signature-256")
    ):
        raise HTTPException(401, "Invalid signature")

    try:
        payload = json.loads(body or b"{}")
    except json.JSONDecodeError as exc:
        raise HTTPException(400, "Invalid JSON") from exc

    messages = parse_webhook(payload)
    # Answer Meta immediately; generating the reply can take seconds.
    for msg in messages:
        background.add_task(_process_message, request.app, msg)
    return {"status": "ok", "received": len(messages)}


def _process_message(app, msg) -> None:
    whatsapp = app.state.whatsapp
    if msg.text is None:
        if whatsapp:
            whatsapp.send_text(msg.sender, UNSUPPORTED_REPLY)
        return
    text = msg.text.strip()[: app.state.settings.max_message_length]
    reply = app.state.conversations.handle(msg.sender, "whatsapp", text, message_id=msg.message_id)
    if reply and whatsapp:
        whatsapp.send_text(msg.sender, reply)
    elif reply:
        logger.warning("WhatsApp is not configured; reply not sent")
