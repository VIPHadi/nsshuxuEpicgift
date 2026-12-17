import os
import time
import logging
import requests

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"
POLL_TIMEOUT = 25
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def tg(method, **data):
    response = requests.post(f"{API}/{method}", json=data, timeout=40)
    response.raise_for_status()
    payload = response.json()
    if not payload.get("ok"):
        raise RuntimeError(payload)
    return payload["result"]

def send(chat_id, text):
    tg("sendMessage", chat_id=chat_id, text=text)

def handle(message):
    chat_id = message["chat"]["id"]
    text = (message.get("text") or "").strip().split()[0].lower() if message.get("text") else ""
    if text in ("/start", "/help"):
        send(chat_id,
             "Epic Gift Analyzer Bot\n\n"
             "الأوامر:\n"
             "/status - حالة البوت\n"
             "/help - المساعدة\n\n"
             "تنبيه: هذه النسخة لا تقرأ نتائج Epic Gift تلقائياً بعد. "
             "تحتاج إلى مصدر بيانات موثوق ومسموح للعبة قبل تفعيل المراقبة.")
    elif text == "/status":
        send(chat_id,
             "البوت يعمل حالياً على GitHub Actions.\n"
             "مراقبة نتائج Rocket: غير مفعّلة بعد؛ لم يتوفر مصدر بيانات موثوق.")
    else:
        send(chat_id, "أمر غير معروف. أرسل /help.")

def main():
    offset = None
    started = time.monotonic()
    max_runtime = 5 * 60 * 60  # 5 hours
    logging.info("Bot started; this worker will run for up to five hours.")
    while time.monotonic() - started < max_runtime:
        try:
            params = {"timeout": POLL_TIMEOUT}
            if offset is not None:
                params["offset"] = offset
            updates = tg("getUpdates", **params)
            for update in updates:
                offset = update["update_id"] + 1
                message = update.get("message")
                if message:
                    handle(message)
        except Exception:
            logging.exception("Polling error; retrying in 10 seconds.")
            time.sleep(10)
    logging.info("Five-hour worker window ended; exiting for replacement run.")

if __name__ == "__main__":
    main()
