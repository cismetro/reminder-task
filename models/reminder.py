from datetime import datetime
from extensions import db

CATEGORIES = ["Trabalho", "Pessoal", "Saúde", "Financeiro", "Educação", "Outros"]
PRIORITIES  = ["Baixa", "Média", "Alta", "Urgente"]
RECURRENCES = ["Nenhuma", "Diária", "Semanal", "Mensal", "Personalizada"]

class Reminder(db.Model):
    __tablename__ = "reminders"
    id          = db.Column(db.Integer, primary_key=True)
    joomla_uid  = db.Column(db.Integer, nullable=False, index=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    category    = db.Column(db.String(50), default="Pessoal")
    priority    = db.Column(db.String(20), default="Média")
    remind_at   = db.Column(db.DateTime, nullable=False)
    recurrence  = db.Column(db.String(20), default="Nenhuma")
    recur_days  = db.Column(db.Integer, default=0)   # para "Personalizada"
    notify_min  = db.Column(db.Integer, default=15)  # minutos antes
    email_notify= db.Column(db.Boolean, default=True)
    completed   = db.Column(db.Boolean, default=False)
    snoozed_until = db.Column(db.DateTime, nullable=True)
    color       = db.Column(db.String(10), default="#4fc9c4")
    sound       = db.Column(db.String(50), default="notificacao1.wav")
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    notified    = db.Column(db.Boolean, default=False)
    acknowledged= db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "id":          self.id,
            "title":       self.title,
            "description": self.description,
            "category":    self.category,
            "priority":    self.priority,
            "remind_at":   self.remind_at.strftime("%Y-%m-%dT%H:%M") if self.remind_at else None,
            "recurrence":  self.recurrence,
            "notify_min":  self.notify_min,
            "email_notify":self.email_notify,
            "completed":   self.completed,
            "color":       self.color,
            "sound":       self.sound,
            "acknowledged":self.acknowledged,
            "notified":    self.notified,
        }
