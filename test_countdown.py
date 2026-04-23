from app import create_app
from extensions import db
from models.reminder import Reminder
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # Pega todos os usuários únicos que já têm algum lembrete ou tenta usar um UID comum
    uids = db.session.query(Reminder.joomla_uid).distinct().all()
    uids = [u[0] for u in uids]
    if not uids:
        # Se não houver nenhum, usa um fixo (ex: o do administrador Marcio se for 901)
        uids = [901]

    now = datetime.now()
    remind_time = now + timedelta(minutes=5)

    for uid in uids:
        test_reminder = Reminder(
            joomla_uid=uid,
            title="TESTE DE CONTAGEM REGRESSIVA",
            description="Este é um teste do timer de 5 minutos.",
            category="Teste",
            priority="Urgente",
            remind_at=remind_time,
            notify_min=15, # Para garantir que envie o alerta imediatamente na próxima checagem do agendador
            email_notify=False
        )
        db.session.add(test_reminder)

    db.session.commit()
    print(f"Lembrete de teste criado para os UIDs: {uids}")
    print(f"Horário programado: {remind_time.strftime('%H:%M:%S')}.")
    print("Aguarde no máximo 1 minuto na Intranet. O sistema deve piscar o Toast e iniciar a contagem regressiva flutuante de 5 minutos!")
