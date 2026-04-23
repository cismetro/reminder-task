import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from email.header import Header
from flask import render_template
from config.config import Config
from models import Reminder

logger = logging.getLogger(__name__)

def send_reminder_email(user_info: dict, reminder: Reminder, minutes_left: int):
    to_email = user_info.get("email")
    if not to_email:
        return

    sender_name = user_info.get("name", "Usuário")
    department = user_info.get("department")
    sender_display = f"{sender_name} - {department}" if department else sender_name
    from_header = formataddr((str(Header(sender_display, 'utf-8')), Config.SMTP_FROM))

    if not Config.SMTP_USER:
        logger.warning("SMTP não configurado; e-mail não enviado.")
        return
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"⏰ Lembrete: {reminder.title} em {minutes_left} min"
        msg["From"]    = from_header
        msg["To"]      = to_email

        body_html = render_template(
            "email_reminder.html",
            reminder=reminder,
            minutes_left=minutes_left,
        )
        msg.attach(MIMEText(body_html, "html", "utf-8"))

        with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT) as srv:
            srv.ehlo()
            srv.starttls()
            srv.login(Config.SMTP_USER, Config.SMTP_PASS)
            srv.sendmail(Config.SMTP_FROM, to_email, msg.as_string())

        logger.info(f"E-mail enviado para {to_email} — lembrete #{reminder.id}")
    except Exception as e:
        logger.error(f"Erro ao enviar e-mail: {e}")
