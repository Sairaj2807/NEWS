# newsbot/tasks.py
import os
import json
import re
from .scraper import fetch_forex_news
from .telegram_sender import (
    send_to_unbiased_group,
    send_to_biased_group,
    send_biased_analysis_to_topics
)
from .deepseek_analyzer import get_structured_analysis

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OLD_JSON_FILE = os.path.join(BASE_DIR, "old_news.json")

TARGET_ASSETS = [
    "CHF", "AUD", "CAD", "NZD", "EUR", "GBP", "DXY","JYP", 
]

def escape_md(text: str) -> str:
    return re.sub(r'([_*\[\]()~`>#+\-=|{}.!])', r'\\\1', text)

def check_and_send_news():
    print("🔁 Checking for news updates...")
    new_news = fetch_forex_news()

    if os.path.exists(OLD_JSON_FILE):
        with open(OLD_JSON_FILE, "r", encoding="utf-8") as f:
            old_data = json.load(f)
            old_titles = {item['title'] for item in old_data.get("news", [])}
    else:
        old_titles = set()

    new_items = [item for item in new_news if item['title'] not in old_titles]

    if new_items:
        print(f"📢 Found {len(new_items)} new articles. Sending...")
        for item in new_items:
            analysis = get_structured_analysis(item['title'], TARGET_ASSETS, item['source'])

            title = escape_md(item['title'])
            source = item['source']
            summary = escape_md(analysis.get("summary", ""))

            # Always send to unbiased + biased main group
            send_to_unbiased_group(title, source, summary)
            #send_to_biased_group(title, source, summary)

            # Send to asset topics (skip Neutral)
            send_biased_analysis_to_topics(analysis)

    else:
        print("🛑 No new articles.")

    with open(OLD_JSON_FILE, "w", encoding="utf-8") as f:
        json.dump({"news": new_news}, f, ensure_ascii=False, indent=4)
