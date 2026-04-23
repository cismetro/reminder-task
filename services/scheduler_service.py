import logging
from datetime import datetime, timedelta
from config.config import Config
from extensions import db, socketio, scheduler
from models import Reminder
from services.auth_service import _joomla_db
from services.email_service import send_reminder_email
from flask import current_app

logger = logging.getLogger(__name__)

escalated_ids = set()

def check_reminders(app):
    """Roda a cada minuto; verifica lembretes próximos e dispara notificações. Também escala lembretes não reconhecidos."""
    with app.app_context():
        now = datetime.now()
        
        # 1. Escalar lembretes atrasados (notificados, não concluídos e não reconhecidos por > 5 min)
        escalations = Reminder.query.filter(
            Reminder.completed == False,
            Reminder.notified  == True,
            Reminder.acknowledged == False,
        ).all()
        for r in escalations:
            if r.id not in escalated_ids:
                effective = r.snoozed_until or r.remind_at
                diff_min = (now - effective).total_seconds() / 60
                if diff_min >= 5:
                    user_info = _get_user_info(r.joomla_uid)
                    owner_name = user_info["name"] if user_info and user_info["name"] else f"User {r.joomla_uid}"
                    payload = r.to_dict()
                    payload["title"] = f"[{owner_name}] {r.title}"
                    socketio.emit("reminder_alert", payload, to="superuser", namespace="/")
                    logger.info(f"Lembrete #{r.id} escalado para superuser (Dono: {owner_name})")
                    escalated_ids.add(r.id)

        # 2. Notificações normais
        reminders = Reminder.query.filter(
            Reminder.completed == False,
            Reminder.notified  == False,
        ).all()

        for r in reminders:
            effective = r.snoozed_until or r.remind_at
            diff_min  = (effective - now).total_seconds() / 60
            
            # Força o disparo ser no máximo 5 minutos antes para evitar bug do cronômetro invisível no front-end
            if diff_min <= min(r.notify_min, 5):
                # Notificação via WebSocket para a sala específica do usuário
                socketio.emit("reminder_alert", r.to_dict(), to=f"user_{r.joomla_uid}", namespace="/")
                logger.info(f"Alerta WebSocket emitido — lembrete #{r.id} para user_{r.joomla_uid}")

                # E-mail
                if r.email_notify:
                    user_info = _get_user_info(r.joomla_uid)
                    if user_info and user_info["email"]:
                        send_reminder_email(user_info, r, int(diff_min))

                # Marcar como notificado
                r.notified = True
                db.session.commit()

                # Recorrência
                _schedule_next_occurrence(r)

def _get_user_info(uid: int) -> dict | None:
    try:
        prefix = Config.JOOMLA_TABLE_PREFIX
        conn   = _joomla_db()
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT u.email, u.name, 
                       (SELECT g.title FROM {prefix}usergroups g
                        INNER JOIN {prefix}user_usergroup_map ugm ON g.id = ugm.group_id
                        WHERE ugm.user_id = u.id AND g.id > 8
                        ORDER BY g.id DESC LIMIT 1) as department
                FROM {prefix}users u 
                WHERE u.id=%s
                """, (uid,)
            )
            row = cur.fetchone()
        conn.close()
        return row if row else None
    except Exception as e:
        logger.error(f"_get_user_info error: {e}")
        return None

def _schedule_next_occurrence(r: Reminder):
    if r.recurrence == "Nenhuma":
        return
    delta = None
    if r.recurrence == "Diária":
        delta = timedelta(days=1)
    elif r.recurrence == "Semanal":
        delta = timedelta(weeks=1)
    elif r.recurrence == "Mensal":
        delta = timedelta(days=30)
    elif r.recurrence == "Personalizada" and r.recur_days > 0:
        delta = timedelta(days=r.recur_days)

    if delta:
        r.remind_at   = r.remind_at + delta
        r.notified    = False
        r.acknowledged = False
        r.snoozed_until = None
        if r.id in escalated_ids:
            escalated_ids.remove(r.id)
        db.session.commit()
        logger.info(f"Próxima ocorrência agendada — lembrete #{r.id}: {r.remind_at}")

def start_scheduler(app):
    scheduler.add_job(lambda: check_reminders(app), "interval", minutes=1, id="check_reminders", replace_existing=True)
    if not scheduler.running:
        scheduler.start()
