import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai.errors import ServerError

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL")


def ask_gemini(message: str, history: list = None) -> str:

    contents = []

    if history:
        for h in history:
            contents.append(h["content"])

    contents.append(message)

    # إعادة المحاولة 3 مرات
    for i in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=contents
            )
            return response.text

        except ServerError:
            time.sleep(2)  # انتظار بسيط ثم إعادة المحاولة

    return "الخدمة مشغولة حالياً، حاول مرة أخرى بعد قليل."