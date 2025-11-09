# newsbot/telegram_sender.py
import requests
import re

UNBIASED_GROUP_ID = -1003014580565
BIASED_GROUP_ID = -1002600232801
TELEGRAM_TOKEN = "7656058871:AAHeUONJQFHUAXPKSViz2OYJSjQeb5qc9So"

ASSET_TOPICS = {
    "CHF": 83,
    "AUD": 84,
    "CAD": 85,
    "NZD": 86,
    "EUR": 3,
    "GBP": 4,
    "DXY": 2,
    "JYP": 1066,
}

def escape_md(text: str) -> str:
    return re.sub(r'([_*\[\]()~`>#+\-=|{}.!])', r'\\\1', text)

def _send_message(chat_id, text, topic_id=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "MarkdownV2"
    }
    if topic_id:
        payload["message_thread_id"] = topic_id
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", data=payload)

def send_to_unbiased_group(title, source, summary):
    msg = f"📰 *{escape_md(title)}*\n🔗 {source}\n\n📌 {summary}"
    _send_message(UNBIASED_GROUP_ID, msg)

def send_to_biased_group(title, source, summary):
    msg = f"📰 *{escape_md(title)}*\n🔗 {source}\n\n📌 {summary}"
    _send_message(BIASED_GROUP_ID, msg)

def send_biased_analysis_to_topics(analysis: dict):
    title = escape_md(analysis.get("headline", ""))
    source = analysis.get("news_source", "")
    summary = escape_md(analysis.get("summary", ""))
    biased_article = escape_md(analysis.get("biased_analysis", {}).get("article", ""))
    conclusion = escape_md(analysis.get("biased_analysis", {}).get("conclusion", ""))
    impacts = analysis.get("forecasted_impact", [])

    for impact in impacts:
        asset = impact.get("asset")
        impact_val = impact.get("impact", "")
        if impact_val not in ["Positive", "Negative"]:  # skip Neutral
            continue

        topic_id = ASSET_TOPICS.get(asset)
        if not topic_id:
            continue

        msg = (
            f"*{title}*\n"
            f"🔗 {source}\n\n"
            f"📌 {summary}\n\n"
            f"📊 {biased_article}\n\n"
            f"👉 {conclusion}\n\n"
            f"Impact on *{escape_md(asset)}*: {escape_md(impact_val)}\n"
            f"Reasoning: {escape_md(impact.get('reasoning', ''))}"
        )
        _send_message(BIASED_GROUP_ID, msg, topic_id=topic_id)
