import pymysql
import json

def check():
    conn = pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password="",
        database="joomla_db",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )
    with conn.cursor() as cur:
        cur.execute("SELECT session_id, guest, userid FROM conjp_session LIMIT 5;")
        rows = cur.fetchall()
        print(json.dumps(rows, indent=2))
    conn.close()

if __name__ == "__main__":
    check()
