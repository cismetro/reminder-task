"""
STR-ReminderTask — Serviço de lembretes integrado ao Joomla ACL
Porta: 5009
"""

import os, logging
from flask import Flask, request
from config.config import Config
from extensions import db, socketio
from routes import init_app as init_routes
from services.scheduler_service import start_scheduler

# Logging
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)
logging.basicConfig(
    filename=os.path.join(BASE_DIR, "logs", "str_reminder.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    socketio.init_app(app, async_mode="threading", cors_allowed_origins="*")

    # Register blueprints
    init_routes(app)

    # WebSockets connect event inside app context or blueprint, but SocketIO doesn't use standard blueprints
    @socketio.on("connect")
    def on_connect():
        user_id = request.args.get("user_id")
        
        # Helper to send pending notifications
        def send_pending_for_user(uid):
            from models import Reminder
            from datetime import datetime
            with app.app_context():
                now = datetime.now()
                pendings = Reminder.query.filter_by(joomla_uid=uid, completed=False, acknowledged=False, notified=True).all()
                for r in pendings:
                    # Only re-emit if time has actually passed or is within notification window
                    effective = r.snoozed_until or r.remind_at
                    diff_min = (effective - now).total_seconds() / 60
                    if diff_min <= min(r.notify_min, 5):
                        socketio.emit("reminder_alert", r.to_dict(), to=f"user_{uid}", namespace="/")
        
        # Helper to send pending escalations to superuser
        def send_pending_escalations():
            from models import Reminder
            from datetime import datetime
            from services.scheduler_service import _get_user_info
            with app.app_context():
                now = datetime.now()
                # Notificados, não concluídos e não reconhecidos
                escalations = Reminder.query.filter_by(completed=False, acknowledged=False, notified=True).all()
                for r in escalations:
                    effective = r.snoozed_until or r.remind_at
                    diff_min = (now - effective).total_seconds() / 60
                    if diff_min >= 5:
                        user_info = _get_user_info(r.joomla_uid)
                        owner_name = user_info["name"] if user_info and user_info["name"] else f"User {r.joomla_uid}"
                        payload = r.to_dict()
                        payload["title"] = f"[{owner_name}] {r.title}"
                        socketio.emit("reminder_alert", payload, to=request.sid, namespace="/")

        if user_id:
            from flask_socketio import join_room
            join_room(f"user_{user_id}")
            logger.info(f"WebSocket conectado (via query): {request.sid} associado ao user_{user_id}")
            send_pending_for_user(int(user_id))
            return

        from services.auth_service import get_joomla_session_from_cookie
        from flask_socketio import join_room
        sess = get_joomla_session_from_cookie()
        if sess:
            join_room(f"user_{sess['userid']}")
            logger.info(f"WebSocket conectado: {request.sid} associado ao user_{sess['userid']}")
            send_pending_for_user(int(sess['userid']))
            if sess.get('username') == "intranetsaudemarcio":
                join_room("superuser")
                send_pending_escalations()
                logger.info(f"WebSocket conectado: {request.sid} associado a superuser")
        else:
            logger.info(f"WebSocket conectado: {request.sid} (Sem sessão Joomla identificada)")

    @socketio.on("acknowledge_reminder")
    def on_acknowledge_reminder(data):
        rem_id = data.get("id")
        if rem_id:
            from models import Reminder
            with app.app_context():
                r = Reminder.query.get(rem_id)
                if r:
                    r.acknowledged = True
                    r.notified = True
                    db.session.commit()
                    logger.info(f"Lembrete {rem_id} reconhecido (acknowledged) pelo usuário.")

    # Set up DB and start scheduler
    with app.app_context():
        db.create_all()
        start_scheduler(app)

    return app

app = create_app()

if __name__ == "__main__":
    print('Iniciando servidor...')
    print('Digite o endereço http://127.0.0.1:5009' + ' em qualquer navegador para iniciar a aplicação')
    print('Digite o endereço http://192.168.76.172:5009' + ' em qualquer navegador para iniciar a aplicação')
    
    # Rodando servidor com suporte a HTTP
    socketio.run(app, host="0.0.0.0", port=5009, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)