from app.db.database import SessionLocal
from app.db.models import User, Conversation, Message


def get_db():
    return SessionLocal()


def get_or_create_user(db, external_id: str):
    user = db.query(User).filter(User.external_id == external_id).first()

    if user:
        return user

    user = User(external_id=external_id)
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_or_create_conversation(db, user_id: int, channel: str = "website"):
    conv = db.query(Conversation).filter(
        Conversation.user_id == user_id,
        Conversation.channel == channel
    ).first()

    if conv:
        return conv

    conv = Conversation(user_id=user_id, channel=channel)
    db.add(conv)
    db.commit()
    db.refresh(conv)

    return conv


def save_message(db, conversation_id: int, role: str, content: str):
    msg = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    db.add(msg)
    db.commit()
    return msg