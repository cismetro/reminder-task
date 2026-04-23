import sys, os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from config.config import Config
import pymysql

def _joomla_db():
    return pymysql.connect(
        host=Config.JOOMLA_DB_HOST,
        port=Config.JOOMLA_DB_PORT,
        user=Config.JOOMLA_DB_USER,
        password=Config.JOOMLA_DB_PASS,
        database=Config.JOOMLA_DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )

try:
    conn = _joomla_db()
    with conn.cursor() as cur:
        prefix = Config.JOOMLA_TABLE_PREFIX
        cur.execute(f"SELECT session_id, client_id, guest, time, userid, username FROM {prefix}session")
        rows = cur.fetchall()
        for r in rows:
            print(r)
except Exception as e:
    print(e)
