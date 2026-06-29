WhatsApp AI Chatbot (FastAPI + Gemini)
This project is a prototype AI chatbot that connects WhatsApp with Google's Gemini model using a FastAPI backend.

It demonstrates a real-time webhook-based architecture for processing WhatsApp messages and generating AI responses.

🚀 Features
WhatsApp Cloud API integration
Real-time webhook processing
AI responses using Google Gemini
FastAPI backend
Modular structure (API / Services / DB ready)
Easily extendable architecture
🏗️ Project Structure
chatbot/ │── app/ │ ├── api/ │ ├── services/ │ ├── db/ │ ├── prompts/ │ └── main.py │ │── data/ │── requirements.txt │── render.yaml │── .env (not included in repo)

⚙️ Setup (Local Development)
1. Install dependencies
pip install -r requirements.txt
2. Create .env file
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
3. Run server
uvicorn app.main:app --reload
🌐 Webhook Setup (WhatsApp)

After deployment, set your webhook URL:

https://your-domain.com/whatsapp
🚀 Deployment

This project is ready for deployment on:

Render
Railway
Any VPS (Linux server)
📌 Notes
This is a prototype project
Designed for learning and future scaling
Architecture is intentionally modular for improvements
🔮 Future Improvements
Persistent database (PostgreSQL / SQLite)
Conversation memory per user
RAG system (documents / PDFs)
Admin dashboard
Queue system for high traffic
Rate limiting & security layer
🧠 Tech Stack
FastAPI
Google Gemini API
WhatsApp Cloud API
Python 3.10+
📜 License

This project is for educational and prototyping purposes. It can be extended and modified freely.


---

# 🔥 ملاحظات مهمة (مختصرة)

## هذا المشروع الآن:
✔ Prototype (نسخة أولية)
✔ يعمل فعلياً
✔ قابل للتطوير
✔ ليس Production كامل بعد

---

# إذا تريد الخطوة التالية (مهم جداً)

أستطيع الآن تطويره لك إلى:

### 🔥 Version 2 (احترافي)
- ذاكرة لكل مستخدم WhatsApp
- قاعدة بيانات حقيقية
- نظام RAG (ملفات + موقعك)
- تحسين الردود
- سرعة أعلى + Queue system
- لوحة تحكم بسيطة

فقط قل:
**":contentReference[oaicite:0]{index=0}"**
