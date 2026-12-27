import os
import telebot
import threading
from flask import Flask
import google.generativeai as genai

# --- AYARLAR ---
TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")

bot = telebot.TeleBot(TOKEN)
genai.configure(api_key=GEMINI_KEY)

# Hızlı model: Pro yerine Flash kullanıyoruz, 3 kat hızlı cevap veriyor
model = genai.GenerativeModel("gemini-2.0-flash")

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot aktif!"

# --- MESAJ GELİNCE ---
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        # Hemen "yazıyor..." göster, kullanıcı beklediğini anlasın
        bot.send_chat_action(message.chat.id, 'typing')
        
        user_text = message.text
        if not user_text:
            return

        # Gemini'ye sor
        response = model.generate_content(user_text)
        reply = response.text

        # Mesaj 4096 karakterden uzunsa Telegram kabul etmez, bölerek gönder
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

# --- BOTU ÇALIŞTIR ---
def run_bot():
    # skip_pending = uyurken gelen eski mesajları yok say, sadece yeniye bak
    # timeout = Telegram'ı daha sık kontrol et
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=10, long_polling_timeout=5)
        except Exception as e:
            print(f"Polling hatası, yeniden başlatılıyor: {e}")
            continue

# Flask ve Bot aynı anda çalışsın diye thread kullanıyoruz
def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    run_bot()
