import asyncio
import logging
import os
import json
import httpx
from datetime import time

from telegram import Bot
from telegram.constants import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
FLOWISE_URL = os.getenv("FLOWISE_URL")  # e.g. https://your-flowise.com/api/v1/prediction/FLOW_ID
SEND_HOUR = int(os.getenv("SEND_HOUR", "9"))
SEND_MINUTE = int(os.getenv("SEND_MINUTE", "0"))
TIMEZONE = os.getenv("TIMEZONE", "Europe/Berlin")


async def call_flowise() -> dict:
    """Call Flowise chatflow and return parsed JSON."""
    payload = {
        "question": "Generate today's German news lesson."
    }
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(FLOWISE_URL, json=payload)
        response.raise_for_status()
        data = response.json()

    # Flowise returns {"text": "..."} or {"answer": "..."}
    raw_text = data.get("text") or data.get("answer") or ""

    # Strip markdown code fences if present
    raw_text = raw_text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[-2] if "```" in raw_text[3:] else raw_text[3:]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    return json.loads(raw_text)


def format_message(lesson: dict) -> str:
    """Format the lesson dict into a Telegram HTML message."""
    title = lesson.get("title", "Heute")
    url = lesson.get("url", "https://www.tagesschau.de")
    source_summary = lesson.get("source_summary", "")
    a2_text = lesson.get("a2_text", "")
    new_words: list = lesson.get("new_words", [])

    # Build vocabulary lines
    vocab_lines = ""
    for i, w in enumerate(new_words[:20], 1):
        word = w.get("word", "")
        translation = w.get("translation", "")
        vocab_lines += f"  {i}. <b>{word}</b> — {translation}\n"

    message = (
        f"🇩🇪 <b>Deutsch täglich</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"📰 <b>{title}</b>\n"
        f"🔗 <a href='{url}'>tagesschau.de</a>\n\n"
        f"<b>📄 Originaltext (Normal):</b>\n"
        f"{source_summary}\n\n"
        f"<b>🟢 A2-Version (einfaches Deutsch):</b>\n"
        f"{a2_text}\n\n"
        f"<b>📚 20 neue Wörter:</b>\n"
        f"{vocab_lines}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<i>Viel Erfolg beim Lernen! 🎯</i>"
    )
    return message


async def send_daily_lesson():
    """Fetch lesson from Flowise and send to Telegram."""
    logger.info("Starting daily lesson generation...")
    bot = Bot(token=TELEGRAM_TOKEN)

    try:
        lesson = await call_flowise()

        if lesson.get("error"):
            logger.warning(f"Flowise returned error: {lesson['error']}")

        text = format_message(lesson)
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=text,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True
        )
        logger.info("Daily lesson sent successfully.")

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Flowise JSON: {e}")
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text="⚠️ Fehler: KI hat kein gültiges JSON zurückgegeben. Bitte später erneut versuchen."
        )
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=f"⚠️ Fehler beim Abrufen der Lektion: {e}"
        )


async def main():
    logger.info(f"Bot starting. Will send lesson at {SEND_HOUR:02d}:{SEND_MINUTE:02d} {TIMEZONE}")

    scheduler = AsyncIOScheduler(timezone=TIMEZONE)
    scheduler.add_job(
        send_daily_lesson,
        trigger=CronTrigger(hour=SEND_HOUR, minute=SEND_MINUTE, timezone=TIMEZONE),
        id="daily_lesson",
        replace_existing=True,
    )
    scheduler.start()

    # Optionally send immediately on first run for testing
    if os.getenv("SEND_ON_START", "false").lower() == "true":
        logger.info("SEND_ON_START=true — sending test message now...")
        await send_daily_lesson()

    # Keep running
    try:
        while True:
            await asyncio.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
        scheduler.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
