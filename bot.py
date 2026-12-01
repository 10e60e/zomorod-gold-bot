
import os
import json
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

API_KEY = os.environ["TALASANJ_API_KEY"]
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL = "@zomorodgoldp"

API_URL = "https://talasanj.info/api/v1/prices"
STATE_FILE = "last_prices.json"

def fa(number):
    return str(number).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))

# دریافت قیمت‌ها
response = requests.get(
    API_URL,
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=20
)
response.raise_for_status()
prices = response.json()["prices"]

current = {
    "طلا ۱۸ عیار": prices["gram18"]["price"],
    "سکه امامی": prices["coin_full"]["price"],
    "دلار آزاد": prices["usd"]["price"],
}

# خواندن قیمت‌های قبلی
try:
    with open(STATE_FILE, "r", encoding="utf-8") as file:
        previous = json.load(file)
except (FileNotFoundError, json.JSONDecodeError):
    previous = {}

# فقط هنگام تغییر قیمت پیام بفرست
if current != previous:
    now = datetime.now(ZoneInfo("Asia/Tehran"))
    message = "🟢 قیمت‌های طلا و ارز | طلا زمرد\n\n"

    for name, price in current.items():
        message += f"▪️ {name}: {fa(f'{price:,}')} تومان\n"

    message += (
        f"\n🕒 زمان بروزرسانی: {fa(now.strftime('%H:%M'))}"
        f"\n\nقیمت‌ها از طلاسنج: https://talasanj.info"
    )

    result = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHANNEL, "text": message},
        timeout=20
    )
    result.raise_for_status()

    with open(STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(current, file, ensure_ascii=False)

    print("قیمت جدید در کانال منتشر شد.")
else:
    print("قیمت‌ها تغییری نکرده‌اند.")
  
