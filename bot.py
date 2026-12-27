from flask import Flask
import threading
import telebot
import google.generativeai as genai
import os
BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_KEY")
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot aktif!"
@bot.message_handler(func=lambda m: True)
def cevapla(message):
    try:
        cevap = model.generate_content(message.text).text
        bot.reply_to(message, cevap)
    except Exception as e:
        bot.reply_to(message, "Bir hata oldu, tekrar dener misin?")
def run_bot():
    bot.infinity_polling()
threading.Thread(target=run_bot).start()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
