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

MODELS = ["gemini-3.8-flash", "gemini-3.8-flash-lite"]

def ask_gemini(text):
    last_error = None
    for m in MODELS:
        try:
            resp = client.models.generate_content(
                model=m,
                contents=text,
                config=types.GenerateContentConfig(
                    thinking_config=types.ThinkingConfig(thinking_level="low")
                )
            )
            return resp.text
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
        bot.send_chat_action(message.chat.id, 'typing')
        user_text = message.text
        if not user_text:
            return
        reply = ask_gemini(user_text)
        if len(reply) > 4000:
            for i in range(0, len(reply), 4000):
                bot.reply_to(message, reply[i:i+4000])
        else:
            bot.reply_to(message, reply)
    except Exception as e:
        print(f"HATA: {e}")
        try:
            bot.reply_to(message, "Bir an takıldım, tekrar yazar mısın?")
        except:
            pass

def run_bot():
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=10, long_polling_timeout=5)
        except Exception as e:
            print(f"Polling hatası: {e}")
            time.sleep(5)
            continue

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    run_bot()
