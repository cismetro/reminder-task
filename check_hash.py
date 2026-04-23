import pymysql
from dotenv import load_dotenv
import os

load_dotenv()

try:
    conn = pymysql.connect(
        host=os.getenv("JOOMLA_DB_HOST", "localhost"),
        port=int(os.getenv("JOOMLA_DB_PORT", 3306)),
        user=os.getenv("JOOMLA_DB_USER", "root"),
        password=os.getenv("JOOMLA_DB_PASS", ""),
        database=os.getenv("JOOMLA_DB_NAME", "joomla"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )

    prefix = os.getenv("JOOMLA_TABLE_PREFIX", "jos_")

    with conn.cursor() as cur:
        cur.execute(f"SELECT username, password FROM {prefix}users LIMIT 5")
        rows = cur.fetchall()
        for r in rows:
            print(f"{r['username']}: {r['password'][:15]}...")
    conn.close()
except Exception as e:
    print("Error:", e)
