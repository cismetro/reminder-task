import sqlite3
import os

try:
    conn = sqlite3.connect(os.path.join(os.path.dirname(__file__), 'instance', 'str_reminders.db'))
    cursor = conn.cursor()
    cursor.execute("ALTER TABLE reminders ADD COLUMN sound VARCHAR(50) DEFAULT 'notificacao1.mp3'")
    conn.commit()
    conn.close()
    print("Database updated.")
except Exception as e:
    print(e)
