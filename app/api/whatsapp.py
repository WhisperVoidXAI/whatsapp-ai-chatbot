from fastapi import APIRouter, Request
import os
from app.services.ai import ask_gemini
from app.services.whatsapp import send_whatsapp_message

router = APIRouter()

VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")


# التحقق من Meta webhook
@router.get("/whatsapp")
def verify_webhook(request: Request):
    params = request.query_params

    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return int(challenge)

    return "Verification failed"


# استقبال الرسائل من WhatsApp
@router.post("/whatsapp")
async def receive_message(request: Request):

    print("🔥 WEBHOOK HIT RECEIVED")

    # قراءة الـ body بأمان
    body = await request.body()

    if not body:
        print("⚠ EMPTY BODY RECEIVED")
        return {"status": "empty"}

    try:
        data = await request.json()
    except Exception:
        print("❌ INVALID JSON")
        print("RAW BODY:", body)
        return {"status": "invalid json"}

    print("📩 RAW DATA:", data)

    # التأكد من بنية Meta
    if "entry" not in data:
        print("⚠ NO ENTRY FIELD")
        return {"status": "no entry"}

    try:
        entry = data["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]

        print("📦 VALUE:", value)

        # بعض الرسائل ليست نص (status update)
        if "messages" not in value:
            print("ℹ NO MESSAGES (status update)")
            return {"status": "no message"}

        message = value["messages"][0]
        text = message["text"]["body"]
        user_phone = message["from"]

        print("💬 MESSAGE:", text)
        print("📱 FROM:", user_phone)

        # AI response
        reply = ask_gemini(text)

        print("🤖 AI REPLY:", reply)

        # إرسال الرد إلى واتساب
        send_whatsapp_message(user_phone, reply)

        return {"status": "ok"}

    except Exception as e:
        print("❌ ERROR PARSING WEBHOOK:", str(e))
        return {"status": "error"}