📡 WhatsApp AI Chatbot (FastAPI + Gemini)

A lightweight AI-powered WhatsApp chatbot backend built with FastAPI and Google Gemini API.
It processes WhatsApp messages in real time via webhooks and generates intelligent responses using an LLM.

This project is designed as a production-ready prototype architecture, structured for scalability and future enhancements.

-------

🚀 Key Features
📩 WhatsApp Cloud API webhook integration
⚡ Real-time message processing
🧠 AI responses powered by Google Gemini
🧩 Modular backend architecture (API / Services / DB)
🗂️ Extensible structure for memory, RAG, and analytics
🔌 Ready for deployment (Render / Railway / VPS)

--------

🏗️ Architecture Overview
chatbot/
│
├── app/
│   ├── api/          # Routes (chat, whatsapp webhooks)
│   ├── services/     # AI, memory, RAG, WhatsApp logic
│   ├── db/           # Database models & connection
│   ├── prompts/      # System prompts
│   └── main.py       # FastAPI entry point
│
├── data/             # Local files / documents
├── requirements.txt
├── render.yaml
└── .env (excluded from repo)

--------

⚙️ Local Setup
1. Install dependencies
pip install -r requirements.txt
2. Create environment variables
Create a .env file:
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
3. Run the server
uvicorn app.main:app --reload
Application will run at:
http://127.0.0.1:8000

---------

🌐 WhatsApp Webhook Setup

After deployment, configure your WhatsApp Cloud API webhook:

https://your-domain.com/whatsapp

---------

🚀 Deployment Options
This project is compatible with:
🔵 Render (recommended for free hosting)
🟢 Railway
🟣 VPS (Ubuntu / Linux servers)

---------

📌 Important Notes
This project is a prototype / foundation system
Not yet production-hardened
Designed for learning, testing, and future scaling
API keys must NEVER be committed to Git

----------

🔮 Planned Improvements
🧠 Persistent conversation memory (per user)
🗄️ PostgreSQL / SQLite integration
📄 RAG system (PDFs, documents, website knowledge)
🧑‍💻 Admin dashboard
⚙️ Queue system for high traffic
🔐 Security layer (rate limiting, validation)

---------

🧠 Tech Stack
FastAPI (Python backend)
Google Gemini API
WhatsApp Cloud API
Uvicorn ASGI server
Python 3.10+

---------

📜 License
This project is intended for educational and prototyping purposes.
It can be freely modified, extended, and deployed.

-----------

⭐ Project Status
✔ Working MVP
✔ WhatsApp integration active
✔ AI response system functional
⚠ Not yet production optimized
