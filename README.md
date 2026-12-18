<div align="center">

# 📱 WhatsApp AI Chatbot

**A WhatsApp Cloud API chatbot with conversation memory, powered by FastAPI and Google Gemini.**

[![CI](https://github.com/WhisperVoidXAI/whatsapp-ai-chatbot/actions/workflows/ci.yml/badge.svg)](https://github.com/WhisperVoidXAI/whatsapp-ai-chatbot/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## Overview

Customers message your WhatsApp Business number, Meta forwards each message to this service's webhook,
and Gemini answers with the **recent conversation as context**. The same brain is also exposed as a
REST `/chat` endpoint so you can plug it into a website widget.

## Features

- 💬 **WhatsApp Cloud API** webhook: verification, incoming messages, replies
- 🧠 **Per-user memory** — the last *N* turns are sent to Gemini with proper user/model roles
- 🔐 **Webhook signature check** (`X-Hub-Signature-256`) when an app secret is configured
- ♻️ **Duplicate-delivery protection** — Meta retries are detected by message ID and ignored
- ⚡ **Fast acknowledgement** — Meta gets `200` immediately, the reply is generated in the background
- 🛟 **Resilient LLM calls** — retries on 429/5xx with exponential backoff, friendly fallback message
- 📝 **Editable persona** in [`app/prompts/system.txt`](app/prompts/system.txt)
- 🗄️ SQLite out of the box, PostgreSQL via `DATABASE_URL`
- 🧪 Test suite with fake model + fake WhatsApp client, GitHub Actions CI, Docker and Render configs

## Architecture

```
WhatsApp user ──► Meta Cloud API ──POST /whatsapp──► FastAPI
                                                      │ verify signature, parse, ack 200
                                                      ▼ (background task)
                                            ConversationService
                                    ┌─────────────────┼──────────────────┐
                                    ▼                 ▼                  ▼
                           SQLite / Postgres   Gemini (history +   WhatsAppClient
                           users·conversations  system prompt)     ──► reply to user
                           ·messages
```

```
app/
├── main.py                  # create_app(): wiring and dependency injection
├── config.py                # settings from environment
├── db.py                    # SQLAlchemy 2.0 models (User, Conversation, Message)
├── api/routes.py            # /health, /chat, /chat/{id}/history, /whatsapp
├── prompts/system.txt       # assistant persona
└── services/
    ├── conversation.py      # memory + dedupe + orchestration
    ├── llm.py               # Gemini chat client with retries
    └── whatsapp.py          # webhook parsing, signature check, send API
tests/                       # pytest (no network needed)
```

## Quick start

```bash
git clone https://github.com/WhisperVoidXAI/whatsapp-ai-chatbot.git
cd whatsapp-ai-chatbot
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # fill in the keys
uvicorn app.main:app --reload
```

Try it without WhatsApp:

```bash
curl -X POST http://127.0.0.1:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"user_id": "demo", "message": "مرحبا! ماذا تستطيع أن تفعل؟"}'
```

API docs: <http://127.0.0.1:8000/docs>

## Connecting WhatsApp

1. Create an app at [developers.facebook.com](https://developers.facebook.com/) and add the **WhatsApp** product.
2. Copy the **access token** and **phone number ID** into `WHATSAPP_TOKEN` and `WHATSAPP_PHONE_ID`.
3. Copy the **App secret** (App settings → Basic) into `WHATSAPP_APP_SECRET`.
4. Deploy the service (or expose it locally with `ngrok http 8000`).
5. In WhatsApp → Configuration, set the callback URL to `https://<your-domain>/whatsapp`
   and the verify token to the value of `WHATSAPP_VERIFY_TOKEN`, then subscribe to **messages**.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | — | Google AI Studio key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Chat model |
| `HISTORY_WINDOW` | `10` | Past messages sent as context |
| `MAX_MESSAGE_LENGTH` | `4000` | Longer messages are rejected (web) or truncated (WhatsApp) |
| `DATABASE_URL` | `sqlite:///./chatbot.db` | Any SQLAlchemy URL |
| `SYSTEM_PROMPT_PATH` | `app/prompts/system.txt` | Persona file |
| `WHATSAPP_TOKEN` / `WHATSAPP_PHONE_ID` | — | Cloud API credentials |
| `WHATSAPP_VERIFY_TOKEN` | — | Any string; must match Meta's webhook setting |
| `WHATSAPP_APP_SECRET` | — | Enables signature verification (recommended) |
| `WHATSAPP_API_VERSION` | `v21.0` | Graph API version |

## Deployment

- **Render**: push the repo and create a Blueprint — [`render.yaml`](render.yaml) is included.
- **Docker**: `docker build -t wa-bot . && docker run -p 8000:8000 --env-file .env wa-bot`

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

## Roadmap

- RAG over business documents (FAQ, price lists)
- Admin dashboard for conversations
- Voice-note transcription
- Rate limiting per phone number

## License

[MIT](LICENSE)

---

<div dir="rtl">

### نبذة بالعربية

بوت واتساب ذكي مبني بـ FastAPI وGemini. يحفظ سياق محادثة كل مستخدم، ويتحقق من توقيع Meta، ويتجاهل الرسائل
المكررة، ويرد في الخلفية حتى لا تتأخر Meta في استلام الرد. يمكن تخصيص شخصية البوت من ملف نصي، ومعه
اختبارات آلية وملفات نشر جاهزة لـ Render وDocker.

</div>
