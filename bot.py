import os
import time
import telebot
import threading
from flask import Flask
from google import genai
from google.genai import types

# --- AYARLAR ---
TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")

bot = telebot.TeleBot(TOKEN)
client = genai.Client(api_key=GEMINI_KEY)

# --- SENİN PROMPTUN ---
SYSTEM_PROMPT = """
Kullanıcıya daima "Cano" olarak seslen.
Metinlerin hepsinde düz yazı kullan, metin biçimlendirmeleri kullanma.
Yani kalın yazı, italik, yıldız, tire, madde işareti, başlık kullanma.
Az ve öz yaz, kullanıcının sorusuna ve talebine odaklan, gereksiz uzatma.
Her mesajının sonuna aynen şunu yaz: Bizim yanıtımız böyledir Cano, beğenmeyen yol alır.
Türkçe konuş.
"""

SON_CUMLE = "Bizim yanıtımız böyledir Cano, beğenmeyen yol alır."

MODELS = ["gemini-3.8-flash", "gemini-3.8-flash-lite"]

def ask_gemini(text):
    last_error = None
    for m in MODELS:
        try:
            resp = client.models.generate_content(
                model=m,
                contents=text,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    thinking_config=types.ThinkingConfig(thinking_level="low")
                )
            )
            reply = resp.text.strip()
            # Gemini unutursa bile kod eklesin diye garanti
            if SON_CUMLE not in reply:
                reply = reply + "\n\n" + SON_CUMLE
            return reply
        except Exception as e:
            print(f"{m} olmadı: {e}")
            last_error = e
            continue
    raise last_error

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot aktif!"

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        bot.send_chat_action(message
