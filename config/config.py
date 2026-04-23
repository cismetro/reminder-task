import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY          = os.getenv("SECRET_KEY", "str-reminder-secret-2024")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URI",
        "sqlite:///str_reminders.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Joomla
    JOOMLA_DB_HOST      = os.getenv("JOOMLA_DB_HOST",   "localhost")
    JOOMLA_DB_PORT      = int(os.getenv("JOOMLA_DB_PORT", 3306))
    JOOMLA_DB_USER      = os.getenv("JOOMLA_DB_USER",   "root")
    JOOMLA_DB_PASS      = os.getenv("JOOMLA_DB_PASS",   "")
    JOOMLA_DB_NAME      = os.getenv("JOOMLA_DB_NAME",   "joomla")
    JOOMLA_TABLE_PREFIX = os.getenv("JOOMLA_TABLE_PREFIX", "jos_")
    JOOMLA_API_BASE     = os.getenv("JOOMLA_API_BASE",  "http://localhost/api/index.php/v1")
    JOOMLA_API_TOKEN    = os.getenv("JOOMLA_API_TOKEN", "")  # Joomla API Token

    # SMTP
    SMTP_HOST   = os.getenv("SMTP_HOST",   "smtp.gmail.com")
    SMTP_PORT   = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER   = os.getenv("SMTP_USER",   "")
    SMTP_PASS   = os.getenv("SMTP_PASS",   "")
    SMTP_FROM   = os.getenv("SMTP_FROM",   "noreply@str.local")

    # Notificação antecipada (minutos)
    NOTIFY_MINUTES_BEFORE = int(os.getenv("NOTIFY_MINUTES_BEFORE", 15))
