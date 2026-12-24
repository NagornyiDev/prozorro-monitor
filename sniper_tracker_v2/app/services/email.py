import os
import logging
from email.message import EmailMessage
import aiosmtplib

logger = logging.getLogger(__name__)

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")

# Автоматически определяем правильный домен в зависимости от сервера (локально или боевой)
IS_PRODUCTION = os.getenv("ENVIRONMENT") == "production"
DEFAULT_FRONTEND_URL = "https://flat-tracker.site" if IS_PRODUCTION else "http://localhost:5173"
FRONTEND_URL = os.getenv("FRONTEND_URL", DEFAULT_FRONTEND_URL)

async def send_reset_password_email(to_email: str, token: str):
    if not SMTP_USER or not SMTP_PASS:
        logger.error("SMTP_USER или SMTP_PASS не заданы в .env")
        return

    reset_link = f"{FRONTEND_URL}/reset-password?token={token}"

    msg = EmailMessage()
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = "Відновлення пароля — Flat Tracker"

    # Красивое HTML-письмо
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="text-align: center; margin-bottom: 20px;">
                <h2 style="color: #2563eb; margin: 0;">Flat Tracker</h2>
            </div>
            <div style="background-color: #f8fafc; border-radius: 12px; padding: 30px; text-align: center; border: 1px solid #e2e8f0;">
                <h3 style="margin-top: 0;">Запит на відновлення пароля</h3>
                <p>Ви отримали цей лист, тому що був створений запит на скидання пароля для вашого акаунта.</p>
                <p>Якщо це були не ви, просто проігноруйте цей лист.</p>
                
                <a href="{reset_link}" style="display: inline-block; background-color: #2563eb; color: white; text-decoration: none; padding: 12px 24px; border-radius: 8px; font-weight: bold; margin: 20px 0;">
                    Створити новий пароль
                </a>
                
                <p style="font-size: 12px; color: #64748b; margin-bottom: 0;">
                    Посилання дійсне протягом 15 хвилин.<br>
                    Або скопіюйте це посилання у браузер:<br>
                    <a href="{reset_link}" style="color: #2563eb;">{reset_link}</a>
                </p>
            </div>
        </body>
    </html>
    """
    
    msg.set_content("Для відновлення пароля перейдіть за посиланням (потрібен HTML-клієнт).")
    msg.add_alternative(html_content, subtype='html')

    try:
        await aiosmtplib.send(
            msg,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            username=SMTP_USER,
            password=SMTP_PASS,
            use_tls=True
        )
        logger.info(f"Письмо для сброса пароля успешно отправлено на {to_email}")
    except Exception as e:
        logger.error(f"Ошибка при отправке письма на {to_email}: {e}")