from fastapi import FastAPI
from app.api.chat import router as chat_router
from app.api.whatsapp import router as whatsapp_router
from app.db.database import Base, engine
import app.db.models

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(chat_router)
app.include_router(whatsapp_router)


@app.get("/")
def home():
    return {"status": "ok"}