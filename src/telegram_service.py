import os
import time
import requests

def send_telegram_notification(text: str) -> dict:
    """Sends a formatted message to your configured Telegram chat."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    response = requests.post(url, json=payload, timeout=15)
    return response.json()

def wait_for_telegram_approval(poll_interval: int = 5) -> str:
    """Polls the Telegram Bot API for a new 'APPROVED' or 'REJECTED' message."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    url = f"https://api.telegram.org/bot{token}/getUpdates"

    # Fetch the latest update_id first so old messages don't trigger immediate approval
    last_update_id = 0
    try:
        initial_res = requests.get(url, timeout=15).json()
        if initial_res.get("result"):
            last_update_id = initial_res["result"][-1]["update_id"]
    except Exception as e:
        print(f"[Telegram Warning] Could not fetch initial offset: {e}")

    print("⏳ Waiting for your decision in Telegram (reply with 'APPROVED' or 'REJECTED')...")

    while True:
        try:
            response = requests.get(url, params={"offset": last_update_id + 1}, timeout=15).json()
            for update in response.get("result", []):
                last_update_id = update["update_id"]
                message_text = update.get("message", {}).get("text", "").strip().upper()

                if "APPROVED" in message_text:
                    return "APPROVED"
                if "REJECTED" in message_text:
                    return "REJECTED"
        except Exception as e:
            print(f"[Telegram Error] Failed while polling updates: {e}")

        time.sleep(poll_interval)
