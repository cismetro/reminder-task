from datetime import datetime
from flask import Blueprint, session, request, render_template
from models.reminder import Reminder, CATEGORIES
from services.auth_service import login_required, get_joomla_users_mapping

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def dashboard():
    uid    = session["joomla_uid"]
    username = session.get("joomla_username", "")
    view   = request.args.get("view", "list")
    sort   = request.args.get("sort", "date")
    cat    = request.args.get("cat", "")
    
    if username == "intranetsaudemarcio":
        q_base = Reminder.query.filter_by(completed=False)
    else:
        q_base = Reminder.query.filter_by(joomla_uid=uid, completed=False)
    if cat:
        q_base = q_base.filter_by(category=cat)
    if sort == "priority":
        order_map = {"Urgente": 0, "Alta": 1, "Média": 2, "Baixa": 3}
        reminders = sorted(q_base.all(), key=lambda r: order_map.get(r.priority, 99))
    elif sort == "category":
        reminders = q_base.order_by(Reminder.category).all()
    else:
        reminders = q_base.order_by(Reminder.remind_at).all()

    if username == "intranetsaudemarcio":
        done_query = Reminder.query.filter_by(completed=True)
    else:
        done_query = Reminder.query.filter_by(joomla_uid=uid, completed=True)
    
    done = done_query.order_by(Reminder.updated_at.desc()).limit(10).all()

    users_map = get_joomla_users_mapping()
    if username == "intranetsaudemarcio":
        stats = {
            "total":    Reminder.query.filter_by(completed=False).count(),
            "today":    Reminder.query.filter(
                            Reminder.completed  == False,
                            Reminder.remind_at  >= datetime.now().replace(hour=0,minute=0,second=0),
                            Reminder.remind_at  <  datetime.now().replace(hour=23,minute=59,second=59),
                        ).count(),
            "urgent":   Reminder.query.filter_by(priority="Urgente", completed=False).count(),
            "done":     Reminder.query.filter_by(completed=True).count(),
        }
    else:
        stats = {
            "total":    Reminder.query.filter_by(joomla_uid=uid, completed=False).count(),
            "today":    Reminder.query.filter(
                            Reminder.joomla_uid == uid,
                            Reminder.completed  == False,
                            Reminder.remind_at  >= datetime.now().replace(hour=0,minute=0,second=0),
                            Reminder.remind_at  <  datetime.now().replace(hour=23,minute=59,second=59),
                        ).count(),
            "urgent":   Reminder.query.filter_by(joomla_uid=uid, priority="Urgente", completed=False).count(),
            "done":     Reminder.query.filter_by(joomla_uid=uid, completed=True).count(),
        }

    return render_template(
        "dashboard.html",
        reminders=reminders,
        done=done,
        view=view,
        sort=sort,
        cat=cat,
        categories=CATEGORIES,
        stats=stats,
        users_map=users_map,
        now=datetime.now(),
    )
