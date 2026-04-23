import csv, io
from datetime import datetime, timedelta
from flask import Blueprint, request, session, jsonify, flash, render_template, redirect, url_for, send_file, abort
from models.reminder import Reminder, CATEGORIES, PRIORITIES, RECURRENCES
from extensions import db
from services.auth_service import login_required
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors as rl_colors

reminders_bp = Blueprint("reminders", __name__)

@reminders_bp.route("/reminder/new", methods=["GET", "POST"])
@login_required
def new_reminder():
    if request.method == "POST":
        r = Reminder(
            joomla_uid  = session["joomla_uid"],
            title       = request.form["title"],
            description = request.form.get("description", ""),
            category    = request.form.get("category", "Pessoal"),
            priority    = request.form.get("priority",  "Média"),
            remind_at   = datetime.strptime(request.form["remind_at"], "%Y-%m-%dT%H:%M"),
            recurrence  = request.form.get("recurrence", "Nenhuma"),
            recur_days  = int(request.form.get("recur_days", 0) or 0),
            notify_min  = int(request.form.get("notify_min", 15)),
            email_notify= "email_notify" in request.form,
            color       = request.form.get("color", "#4fc9c4"),
            sound       = request.form.get("sound", "notificacao1.wav"),
        )
        db.session.add(r)
        db.session.commit()
        flash("Lembrete criado com sucesso!", "success")
        return redirect(url_for("dashboard.dashboard"))

    return render_template(
        "reminder_form.html",
        reminder=None,
        categories=CATEGORIES,
        priorities=PRIORITIES,
        recurrences=RECURRENCES,
        action="new",
    )

@reminders_bp.route("/reminder/<int:rid>/edit", methods=["GET", "POST"])
@login_required
def edit_reminder(rid):
    username = session.get("joomla_username", "")
    if username == "intranetsaudemarcio":
        r = Reminder.query.filter_by(id=rid).first_or_404()
    else:
        r = Reminder.query.filter_by(id=rid, joomla_uid=session["joomla_uid"]).first_or_404()
    if request.method == "POST":
        r.title       = request.form["title"]
        r.description = request.form.get("description", "")
        r.category    = request.form.get("category", r.category)
        r.priority    = request.form.get("priority",  r.priority)
        r.remind_at   = datetime.strptime(request.form["remind_at"], "%Y-%m-%dT%H:%M")
        r.recurrence  = request.form.get("recurrence", r.recurrence)
        r.recur_days  = int(request.form.get("recur_days", 0) or 0)
        r.notify_min  = int(request.form.get("notify_min", 15))
        r.email_notify= "email_notify" in request.form
        r.color       = request.form.get("color", r.color)
        r.sound       = request.form.get("sound", r.sound)
        r.notified    = False
        db.session.commit()
        flash("Lembrete atualizado!", "success")
        return redirect(url_for("dashboard.dashboard"))

    return render_template(
        "reminder_form.html",
        reminder=r,
        categories=CATEGORIES,
        priorities=PRIORITIES,
        recurrences=RECURRENCES,
        action="edit",
    )

@reminders_bp.route("/reminder/<int:rid>/delete", methods=["POST"])
@login_required
def delete_reminder(rid):
    username = session.get("joomla_username", "")
    if username == "intranetsaudemarcio":
        r = Reminder.query.filter_by(id=rid).first_or_404()
    else:
        r = Reminder.query.filter_by(id=rid, joomla_uid=session["joomla_uid"]).first_or_404()
    db.session.delete(r)
    db.session.commit()
    flash("Lembrete excluído.", "info")
    return redirect(url_for("dashboard.dashboard"))

@reminders_bp.route("/reminder/<int:rid>/complete", methods=["POST"])
@login_required
def complete_reminder(rid):
    username = session.get("joomla_username", "")
    if username == "intranetsaudemarcio":
        r = Reminder.query.filter_by(id=rid).first_or_404()
    else:
        r = Reminder.query.filter_by(id=rid, joomla_uid=session["joomla_uid"]).first_or_404()
    r.completed = True
    db.session.commit()
    return jsonify({"ok": True})

@reminders_bp.route("/reminder/<int:rid>/snooze", methods=["POST"])
@login_required
def snooze_reminder(rid):
    username = session.get("joomla_username", "")
    if username == "intranetsaudemarcio":
        r = Reminder.query.filter_by(id=rid).first_or_404()
    else:
        r = Reminder.query.filter_by(id=rid, joomla_uid=session["joomla_uid"]).first_or_404()
    minutes = int(request.json.get("minutes", 10))
    r.snoozed_until = datetime.now() + timedelta(minutes=minutes)
    r.notified = False
    db.session.commit()
    return jsonify({"ok": True, "snoozed_until": r.snoozed_until.isoformat()})

@reminders_bp.route("/api/reminders")
@login_required
def api_reminders():
    uid = session["joomla_uid"]
    username = session.get("joomla_username", "")
    if username == "intranetsaudemarcio":
        reminders = Reminder.query.all()
    else:
        reminders = Reminder.query.filter_by(joomla_uid=uid).all()
    return jsonify([r.to_dict() for r in reminders])

@reminders_bp.route("/export/<fmt>")
@login_required
def export(fmt):
    uid = session["joomla_uid"]
    username = session.get("joomla_username", "")
    if username == "intranetsaudemarcio":
        rows = Reminder.query.order_by(Reminder.remind_at).all()
    else:
        rows = Reminder.query.filter_by(joomla_uid=uid).order_by(Reminder.remind_at).all()
    headers = ["ID","Título","Descrição","Categoria","Prioridade","Data/Hora","Recorrência","Concluído"]

    if fmt == "csv":
        out = io.StringIO()
        w   = csv.writer(out)
        w.writerow(headers)
        for r in rows:
            w.writerow([r.id, r.title, r.description, r.category, r.priority,
                        r.remind_at.strftime("%d/%m/%Y %H:%M"), r.recurrence,
                        "Sim" if r.completed else "Não"])
        out.seek(0)
        return send_file(
            io.BytesIO(out.getvalue().encode("utf-8-sig")),
            mimetype="text/csv",
            as_attachment=True,
            download_name="lembretes.csv",
        )

    elif fmt == "xlsx":
        wb = Workbook()
        ws = wb.active
        ws.title = "Lembretes"
        ws.append(headers)
        for r in rows:
            ws.append([r.id, r.title, r.description, r.category, r.priority,
                       r.remind_at.strftime("%d/%m/%Y %H:%M"), r.recurrence,
                       "Sim" if r.completed else "Não"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        return send_file(buf, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                         as_attachment=True, download_name="lembretes.xlsx")

    elif fmt == "pdf":
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4)
        style = getSampleStyleSheet()
        data  = [headers] + [
            [r.id, r.title[:30], r.description[:30], r.category, r.priority,
             r.remind_at.strftime("%d/%m/%Y %H:%M"), r.recurrence,
             "Sim" if r.completed else "Não"]
            for r in rows
        ]
        t = Table(data, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), rl_colors.HexColor("#4fc9c4")),
            ("TEXTCOLOR",  (0,0), (-1,0), rl_colors.white),
            ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [rl_colors.white, rl_colors.HexColor("#f0fafb")]),
            ("GRID",       (0,0), (-1,-1), 0.5, rl_colors.HexColor("#cccccc")),
            ("FONTSIZE",   (0,0), (-1,-1), 7),
        ]))
        doc.build([Paragraph("Lembretes — STR-ReminderTask", style["Title"]), t])
        buf.seek(0)
        return send_file(buf, mimetype="application/pdf",
                         as_attachment=True, download_name="lembretes.pdf")

    abort(404)
