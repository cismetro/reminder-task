import os
import sys

# Ensure reminder-task is in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from services.auth_service import verify_joomla_session

# We don't have the password, we can just read the hash and check it with a password we know or just check the user fetched
username = "intranetsaudemarcio"

def db_check():
    from config.config import Config
    import pymysql
    print("Connecting to DB:", Config.JOOMLA_DB_NAME)
    conn = pymysql.connect(
        host=Config.JOOMLA_DB_HOST,
        port=Config.JOOMLA_DB_PORT,
        user=Config.JOOMLA_DB_USER,
        password=Config.JOOMLA_DB_PASS,
        database=Config.JOOMLA_DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )
    with conn.cursor() as cur:
        prefix = Config.JOOMLA_TABLE_PREFIX
        print("Executing exact query from auth_service...")
        cur.execute(
            f"SELECT id, name, username, email, block, password "
            f"FROM {prefix}users WHERE username=%s AND block=0",
            (username,)
        )
        user = cur.fetchone()
        if user:
            print("User fetched successfully:")
            print("id:", user["id"], "username:", user["username"], "block:", user["block"])
            print("password_hash:", user["password"][:15], "...")
        else:
            print("User not found or blocked!")
    conn.close()

db_check()
