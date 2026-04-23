import logging
import pymysql
import requests
from functools import wraps
from flask import session, redirect, url_for, request
from config.config import Config

logger = logging.getLogger(__name__)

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

def verify_joomla_session(username: str, password: str):
    logger.info(f"==> Iniciando verify_joomla_session para o usuário: '{username}'")
    try:
        prefix = Config.JOOMLA_TABLE_PREFIX
        conn   = _joomla_db()
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT id, name, username, email, block, password "
                f"FROM {prefix}users WHERE username=%s AND block=0",
                (username,)
            )
            user = cur.fetchone()
        conn.close()
        if not user:
            logger.warning(f"==> Falha: Usuário '{username}' não encontrado ou bloqueado.")
            return None

        stored_hash = user["password"]
        import bcrypt
        
        # Logging partial hash for safety
        logger.info(f"==> Usuário encontrado. Senha armazenada começa com: '{stored_hash[:10]}...'")

        if stored_hash.startswith("$2y$"):      # bcrypt Joomla PHP
            check_hash = stored_hash.replace("$2y$", "$2b$", 1)
            logger.info("==> Validando hash como bcrypt PHP ($2y$)")
            if bcrypt.checkpw(password.encode(), check_hash.encode()):
                logger.info("==> SENHA VÁLIDA!")
                return user
            else:
                logger.warning("==> Senha INCORRETA (bcrypt).")
        elif stored_hash.startswith("$2"):      # Outros bcrypts
            logger.info("==> Validando hash como bcrypt genérico")
            if bcrypt.checkpw(password.encode(), stored_hash.encode()):
                logger.info("==> SENHA VÁLIDA!")
                return user
            else:
                logger.warning("==> Senha INCORRETA (bcrypt genérico).")
        else:                                   # MD5 Joomla legado
            logger.info("==> Validando hash como MD5")
            import hashlib
            parts = stored_hash.split(":")
            if len(parts) == 2:
                h, salt = parts
                if hashlib.md5((password + salt).encode()).hexdigest() == h:
                    logger.info("==> SENHA VÁLIDA!")
                    return user
                else:
                    logger.warning("==> Senha INCORRETA (MD5 saltado).")
            else:
                # md5 simples
                if hashlib.md5(password.encode()).hexdigest() == stored_hash:
                    logger.info("==> SENHA VÁLIDA!")
                    return user
                else:
                    logger.warning("==> Senha INCORRETA (MD5 simples).")
        return None
    except Exception as e:
        logger.error(f"Joomla DB auth error: {e}", exc_info=True)
        return None

def verify_joomla_api(username: str, password: str):
    try:
        r = requests.post(
            f"{Config.JOOMLA_API_BASE}/users/login",
            json={"username": username, "password": password},
            timeout=5,
        )
        if r.status_code == 200:
            return r.json().get("data")
    except Exception as e:
        logger.warning(f"Joomla API auth fallback: {e}")
    return None

def get_joomla_groups(uid: int) -> list:
    try:
        prefix = Config.JOOMLA_TABLE_PREFIX
        conn   = _joomla_db()
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT g.title FROM {prefix}usergroups g "
                f"JOIN {prefix}user_usergroup_map m ON g.id=m.group_id "
                f"WHERE m.user_id=%s",
                (uid,)
            )
            rows = cur.fetchall()
        conn.close()
        return [r["title"] for r in rows]
    except Exception as e:
        logger.error(f"get_joomla_groups error: {e}")
        return []

def get_joomla_users_mapping() -> dict:
    try:
        prefix = Config.JOOMLA_TABLE_PREFIX
        conn   = _joomla_db()
        with conn.cursor() as cur:
            cur.execute(f"SELECT id, name FROM {prefix}users")
            rows = cur.fetchall()
        conn.close()
        return {r["id"]: r["name"] for r in rows}
    except Exception as e:
        logger.error(f"get_joomla_users_mapping error: {e}")
        return {}

def get_joomla_session_from_cookie():
    try:
        from flask import request
        logger.info(f"==> get_joomla_session_from_cookie: Cookies recebidos na requisição: {list(request.cookies.keys())}")
        for cookie_name, cookie_val in request.cookies.items():
            if len(cookie_name) == 32:
                prefix = Config.JOOMLA_TABLE_PREFIX
                conn   = _joomla_db()
                with conn.cursor() as cur:
                    cur.execute(
                        f"SELECT s.userid, u.username, u.name, u.email "
                        f"FROM {prefix}session s "
                        f"JOIN {prefix}users u ON s.userid = u.id "
                        f"WHERE s.session_id=%s "
                        f"AND s.userid > 0 "
                        f"AND s.time > (UNIX_TIMESTAMP() - 3600)",
                        (cookie_val,)
                    )
                    sess = cur.fetchone()
                conn.close()
                if sess:
                    return sess
    except Exception as e:
        logger.error(f"get_joomla_session_from_cookie error: {e}")
    return None

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        sess = get_joomla_session_from_cookie()
        if sess:
            session["joomla_uid"] = sess["userid"]
            session["joomla_username"] = sess["username"]
            session["joomla_name"] = sess["name"]
            session["joomla_email"] = sess["email"]
            if "joomla_groups" not in session:
                session["joomla_groups"] = get_joomla_groups(sess["userid"])
            return f(*args, **kwargs)
        
        # Redireciona para o login local como fallback
        return redirect(url_for("auth.login", next=request.url))
    return decorated
