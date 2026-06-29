from fastapi import APIRouter
from app.services.ai import ask_gemini
from app.services.memory import (
    get_db,
    get_or_create_user,
    get_or_create_conversation,
    save_message
)
from app.db.models import Message

router = APIRouter()


@router.post("/chat")
def chat(payload: dict):
    db = get_db()

    message = payload.get("message")
    user_id = payload.get("user_id", "guest_1")

    # 1) المستخدم
    user = get_or_create_user(db, user_id)

    # 2) المحادثة
    conv = get_or_create_conversation(db, user.id)

    # 3) حفظ رسالة المستخدم
    save_message(db, conv.id, "user", message)

    # 4) جلب آخر 10 رسائل (ذاكرة)
    history_rows = db.query(Message).filter(
        Message.conversation_id == conv.id
    ).order_by(Message.id.desc()).limit(10).all()

    history_rows.reverse()

    history = [
        {"role": m.role, "content": m.content}
        for m in history_rows
    ]

    # 5) الذكاء الاصطناعي
    reply = ask_gemini(message, history)

    # 6) حفظ رد AI
    save_message(db, conv.id, "assistant", reply)

    return {
        "reply": reply
    }