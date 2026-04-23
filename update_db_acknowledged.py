import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'instance', 'str_reminders.db')

try:
    print(f"Connecting to database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Adicionando o campo acknowledged
    cursor.execute("ALTER TABLE reminders ADD COLUMN acknowledged BOOLEAN DEFAULT FALSE;")
    
    conn.commit()
    conn.close()
    print("Database updated: acknowledged column added to reminders table.")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("Column 'acknowledged' already exists in the database.")
    else:
        print(f"Database error: {e}")
except Exception as e:
    print(f"Error: {e}")
