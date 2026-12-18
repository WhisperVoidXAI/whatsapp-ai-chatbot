"""WhatsApp Cloud API: webhook parsing, signature verification and sending messages."""

from __future__ import annotations

import hashlib
import hmac
import logging
from dataclasses import dataclass
from typing import Any

import httpx

logger = logging.getLogger(__name__)

GRAPH_URL = "https://graph.facebook.com"
WHATSAPP_MAX_TEXT = 4096


@dataclass(frozen=True)
class IncomingMessage:
    message_id: str
    sender: str
    type: str
    text: str | None


def verify_signature(app_secret: str, body: bytes, header: str | None) -> bool:
    """Check Meta's ``X-Hub-Signature-256`` header (HMAC-SHA256 of the raw body)."""
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(app_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header.removeprefix("sha256="))


def parse_webhook(payload: dict[str, Any]) -> list[IncomingMessage]:
    """Extract incoming messages from a webhook payload; status updates are ignored."""
    messages: list[IncomingMessage] = []
    for entry in payload.get("entry") or []:
        for change in entry.get("changes") or []:
            for msg in (change.get("value") or {}).get("messages") or []:
                try:
                    text = msg.get("text", {}).get("body") if msg.get("type") == "text" else None
                    messages.append(IncomingMessage(msg["id"], msg["from"], msg.get("type", "unknown"), text))
                except KeyError:
                    logger.warning("Skipping malformed message: %s", msg)
    return messages


class WhatsAppClient:
    def __init__(self, token: str, phone_id: str, api_version: str = "v21.0", timeout: float = 15.0) -> None:
        self._url = f"{GRAPH_URL}/{api_version}/{phone_id}/messages"
        self._headers = {"Authorization": f"Bearer {token}"}
        self._timeout = timeout

    def send_text(self, to: str, text: str) -> bool:
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text[:WHATSAPP_MAX_TEXT]},
        }
        try:
            response = httpx.post(self._url, headers=self._headers, json=payload, timeout=self._timeout)
            response.raise_for_status()
            return True
        except httpx.HTTPError as exc:
            logger.error("Failed to send WhatsApp message to %s: %s", to[-4:].rjust(len(to), "*"), exc)
            return False
