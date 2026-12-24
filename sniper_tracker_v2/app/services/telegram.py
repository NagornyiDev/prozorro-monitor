import os
import json
import logging
import httpx
from sqlalchemy import select
from app.core.database import async_session_maker
from app.models.domain import User

logger = logging.getLogger(__name__)
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_TELEGRAM_ID = os.getenv("ADMIN_TELEGRAM_ID")
WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")


async def send_telegram_message(chat_id: int, text: str):
    """Надсилання базових системних сповіщень у Telegram."""
    if not BOT_TOKEN or not chat_id:
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=10.0)
            if response.status_code != 200:
                logger.error(f"Помилка Telegram API: {response.text}")
        except Exception as e:
            logger.error(f"Збій з'єднання з Telegram: {e}")


async def send_tender_alert(chat_id: int, tender: dict, task_title: str):
    """Надсилає структуровану картку нової закупівлі Prozorro у Telegram."""
    if not BOT_TOKEN or not chat_id:
        return

    amount = tender.get("amount")
    amount_str = f"{amount:,.2f} {tender.get('currency', 'UAH')}" if amount is not None else "Не вказано"

    text = (
        f"🏛 <b>Новий тендер за правилом «{task_title}»</b>\n\n"
        f"📌 <b>{tender.get('title', 'Без назви')}</b>\n"
        f"🏢 <b>Замовник:</b> {tender.get('procuring_entity') or 'Не вказано'}\n"
        f"💰 <b>Очікувана вартість:</b> {amount_str}\n"
        f"📂 <b>Код CPV:</b> <code>{tender.get('cpv_code') or '—'}</code>\n"
        f"📊 <b>Статус:</b> <code>{tender.get('status') or '—'}</code>\n"
        f"🆔 <b>Номер:</b> <code>{tender.get('tender_ua_id') or tender.get('tender_id')}</code>"
    )

    reply_markup = {
        "inline_keyboard": [
            [{"text": "🔗 Відкрити на Prozorro", "url": tender.get("tender_url", "https://prozorro.gov.ua")}]
        ]
    }

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": json.dumps(reply_markup),
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=10.0)
            if response.status_code != 200:
                logger.error(f"Помилка під час надсилання картки тендера: {response.text}")
        except Exception as e:
            logger.error(f"Збій під час надсилання картки тендера: {e}")


async def link_telegram_account(chat_id: int, token: str):
    """Прив'язує Telegram chat_id до облікового запису користувача за токеном."""
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.telegram_connect_token == token))
        user = result.scalars().first()

        if user:
            user.telegram_chat_id = chat_id
            user.telegram_connect_token = None
            session.add(user)
            await session.commit()
            await send_telegram_message(
                chat_id,
                "✅ <b>Успішно!</b> Ваш Telegram прив'язано до системи Prozorro Monitor.\n"
                "Сповіщення про нові публічні закупівлі надходитимуть сюди автоматично.",
            )
        else:
            await send_telegram_message(chat_id, "❌ Помилка: невірний або застарілий токен підключення.")


async def set_telegram_webhook():
    """Реєструє Webhook у Telegram лише за наявності змінної TELEGRAM_WEBHOOK_URL."""
    if not BOT_TOKEN or not WEBHOOK_URL:
        logger.info("TELEGRAM_WEBHOOK_URL не задано — вебхук не перезаписується (локальний режим).")
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json={"url": WEBHOOK_URL})
            logger.info(f"Статус налаштування Webhook: {response.status_code}")
        except Exception as e:
            logger.error(f"Збій під час налаштування Webhook: {e}")


async def process_telegram_update(update_data: dict):
    """Обробляє вхідні повідомлення від Telegram Bot API."""
    try:
        message = update_data.get("message", {})
        if not message:
            return

        text = message.get("text", "")
        chat_id = message.get("chat", {}).get("id")

        if text.startswith("/start "):
            token = text.split(" ")[1]
            await link_telegram_account(chat_id, token)
        elif text == "/start":
            await send_telegram_message(
                chat_id,
                "👋 Вітаю у <b>Prozorro Monitor</b>! Підключіть Telegram в особистому кабінеті для отримання оперативних сповіщень.",
            )
    except Exception as e:
        logger.error(f"Помилка під час обробки вебхука Telegram: {e}")