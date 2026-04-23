import logging
from flask import Blueprint, request, session, flash, render_template, redirect, url_for
from services.auth_service import verify_joomla_session, get_joomla_groups

logger = logging.getLogger(__name__)
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Tenta SSO primeiro
    from services.auth_service import get_joomla_session_from_cookie, verify_joomla_session, get_joomla_groups
    sess = get_joomla_session_from_cookie()
    if sess:
        session["joomla_uid"] = sess["userid"]
        session["joomla_username"] = sess["username"]
        session["joomla_name"] = sess["name"]
        session["joomla_email"] = sess["email"]
        if "joomla_groups" not in session:
            session["joomla_groups"] = get_joomla_groups(sess["userid"])
        return redirect(url_for("dashboard.dashboard"))
        
    # Fallback para formulário manual se o cookie falhar (ex: acessando por IPs ou de fora)
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = verify_joomla_session(username, password)
        if not user:
            flash("Usuário ou senha inválidos.", "danger")
            return render_template("login.html")

        session["joomla_uid"]      = user["id"]
        session["joomla_username"] = user["username"]
        session["joomla_name"]     = user["name"]
        session["joomla_email"]    = user["email"]
        session["joomla_groups"]   = get_joomla_groups(user["id"])
        logger.info(f"Login: {username} (uid={user['id']})")
        nxt = request.args.get("next") or url_for("dashboard.dashboard")
        return redirect(nxt)

    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
