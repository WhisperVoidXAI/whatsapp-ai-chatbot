"""Conversation memory: users, per-channel conversations and message history."""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db import Conversation, Message, User
from app.services.llm import ChatModel, Turn

logger = logging.getLogger(__name__)


class ConversationService:
    def __init__(self, sessions: sessionmaker, model: ChatModel, history_window: int = 10) -> None:
        self.sessions = sessions
        self.model = model
        self.history_window = history_window

    @staticmethod
    def _get_or_create_conversation(db: Session, external_user_id: str, channel: str) -> Conversation:
        user = db.scalar(select(User).where(User.external_id == external_user_id))
        if user is None:
            user = User(external_id=external_user_id)
            db.add(user)
            db.flush()
        conv = db.scalar(
            select(Conversation).where(Conversation.user_id == user.id, Conversation.channel == channel)
        )
        if conv is None:
            conv = Conversation(user_id=user.id, channel=channel)
            db.add(conv)
            db.flush()
        return conv

    def _history(self, db: Session, conversation_id: int) -> list[Turn]:
        rows = db.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.id.desc())
            .limit(self.history_window)
        ).all()
        return [Turn(m.role, m.content) for m in reversed(rows)]

    def handle(self, external_user_id: str, channel: str, text: str, message_id: str | None = None) -> str | None:
        """Store the user message, ask the model with recent history and store the reply.

        Returns ``None`` when ``message_id`` was already processed (duplicate webhook delivery).
        """
        with self.sessions() as db:
            conv = self._get_or_create_conversation(db, external_user_id, channel)
            history = self._history(db, conv.id)
            db.add(Message(conversation_id=conv.id, role="user", content=text, external_id=message_id))
            try:
                db.commit()
            except IntegrityError:
                db.rollback()
                logger.info("Duplicate message %s ignored", message_id)
                return None
            conv_id = conv.id

        reply = self.model.reply(history, text)

        with self.sessions() as db:
            db.add(Message(conversation_id=conv_id, role="assistant", content=reply))
            db.commit()
        return reply

    def history(self, external_user_id: str, channel: str) -> list[Turn]:
        with self.sessions() as db:
            user = db.scalar(select(User).where(User.external_id == external_user_id))
            if user is None:
                return []
            conv = db.scalar(
                select(Conversation).where(Conversation.user_id == user.id, Conversation.channel == channel)
            )
            return self._history(db, conv.id) if conv else []
