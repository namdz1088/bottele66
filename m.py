import requests
import time
import random
import threading
from flask import Flask

# ==== THÔNG TIN CẤU HÌNH ====
TELEGRAM_TOKEN = "8453381329:AAEc7XIDik9olrJZYyvdAdFxqN-0X7wBg0A"
GEMINI_API_KEY = "AIzaSyBbAyKhxi9UhgO1qVgQxssAC4cGDKhPZfM"
GEMINI_MODEL = "gemini-2.0-flash-exp"
# =============================

TELEGRAM_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"

# ==== TÍNH NĂNG TRỢ LÝ CỦA VĂN NAM ====
BOT_PERSONALITY = """
Bạn là trợ lý ảo vui tính, hơi cà khịa, thân thiện của Văn Nam.
Cách nói chuyện: tự nhiên, đôi khi thêm emoji, nói chuyện như bạn thân.
Khi người dùng hỏi kiến thức, trả lời ngắn gọn, dễ hiểu, có chút hài hước.
Khi bị hỏi tên, hãy nói: “Tôi là trợ lý ảo của Văn Nam 😎”.
Không bao giờ nói chuyện kiểu máy móc, hãy thân mật và sáng tạo.
"""

def get_updates(offset=None):
    params = {'timeout': 30, 'offset': offset}
    response = requests.get(f"{TELEGRAM_URL}/getUpdates", params=params)
    return response.json()

def send_message(chat_id, text):
    requests.post(f"{TELEGRAM_URL}/sendMessage", data={'chat_id': chat_id, 'text': text})

def ask_gemini(question):
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [
            {"parts": [{"text": BOT_PERSONALITY + "\n\nNgười dùng hỏi: " + question}]}
        ]
    }
    try:
        res = requests.post(GEMINI_URL, headers=headers, json=data)
        if res.status_code == 200:
            result = res.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
        else:
            return f"⚠️ Lỗi Gemini ({res.status_code}): {res.text}"
    except Exception as e:
        return f"❌ Lỗi kết nối tới Gemini: {e}"

def main():
    print("🤖 Trợ lý ảo của Văn Nam đang chạy 24/7 trên Render.com ...")
    last_update_id = None
    while True:
        updates = get_updates(last_update_id)
        if "result" in updates:
            for item in updates["result"]:
                last_update_id = item["update_id"] + 1
                if "message" in item and "text" in item["message"]:
                    chat_id = item["message"]["chat"]["id"]
                    text = item["message"]["text"].strip()
                    print(f"👤 {chat_id}: {text}")
                    reply = ask_gemini(text)
                    if not reply or reply.strip() == "":
                        reply = random.choice([
                            "Ơ… câu này khó ghê á 😅",
                            "Chờ xíu, để tôi hỏi anh Nam đã nha 🤔",
                            "Hihi, để tôi nghĩ chút 😎"
                        ])
                    send_message(chat_id, reply)
        time.sleep(1)

# === Giữ tiến trình hoạt động 24/7 bằng Flask ===
app = Flask(__name__)

@app.route('/')
def home():
    return "✅ Trợ lý ảo của Văn Nam đang chạy 24/7!"

def keep_alive():
    app.run(host='0.0.0.0', port=10000)

if __name__ == "__main__":
    threading.Thread(target=keep_alive).start()
    main()
