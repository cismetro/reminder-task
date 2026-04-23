import time
import socketio
import sqlite3
import os
from datetime import datetime, timedelta

db_path = os.path.join(os.path.dirname(__file__), 'instance', 'str_reminders.db')

# 1. Preparar o banco de dados com um lembrete pendente para o user_id 9999
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute('DELETE FROM reminders WHERE joomla_uid = 9999') # Limpar sujeira

test_remind_time = (datetime.now() - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")

cursor.execute('''
    INSERT INTO reminders (joomla_uid, title, description, category, priority, remind_at, recurrence, recur_days, notify_min, email_notify, completed, snoozed_until, color, sound, created_at, updated_at, notified, acknowledged)
    VALUES (
        9999, 'Teste Persistência', 'Lembrete não reconhecido pelo frontend!', 'Trabalho', 'Alta', ?, 'Nenhuma', 0, 15, 0, 0, NULL, '#ff0000', 'notificacao1.mp3', ?, ?, 1, 0
    )
''', (test_remind_time, test_remind_time, test_remind_time))
rem_id = cursor.lastrowid
conn.commit()
conn.close()

print(f"Lembrete ID {rem_id} criado no banco como pendente (notified=1, acknowledged=0).")

# 2. Conectar como cliente
sio = socketio.Client()
alertas_recebidos = []

@sio.on('reminder_alert')
def on_alert(data):
    print(f"\n[CLIENTE] 🔴 Alerta recebido via WebSocket: {data['title']} (ID: {data['id']})")
    alertas_recebidos.append(data)
    
    # 3. Frontend envia o 'acknowledge_reminder' simulando o clique em "Ciente, Obrigado!"
    print(f"[CLIENTE] 🟢 Clicando em 'Ciente, Obrigado!' e enviando acknowledge para ID {data['id']}...")
    sio.emit('acknowledge_reminder', {'id': data['id']})

# Simulando abertura do portal da intranet com usuário logado (usando query do user_id pq joomla session em cli no windows é difícil)
print("\n[CLIENTE] Simulando primeira conexao ao portal (abre aba)...")
sio.connect('http://127.0.0.1:5009?user_id=9999')
sio.sleep(2)  # Aguarda processamento
sio.disconnect()
print("[CLIENTE] Primeira aba fechada.")

print("\n--- Verificando estado no Banco de Dados ---")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute('SELECT acknowledged FROM reminders WHERE id = ?', (rem_id,))
estado = cursor.fetchone()[0]
conn.close()
print(f"Estado 'acknowledged' no banco para ID {rem_id} e: {estado} (1 = True, 0 = False)")

# 4. Conectar novamente para verificar se a notificação é re-emitida
print("\n[CLIENTE] Simulando segunda conexao ao portal (reabrindo a janela depois de confirmar)...")
alertas_recebidos.clear()
sio.connect('http://127.0.0.1:5009?user_id=9999')
sio.sleep(2)
sio.disconnect()
print(f"[CLIENTE] Total de alertas resgatados na segunda conexao (deve ser 0): {len(alertas_recebidos)}")

if len(alertas_recebidos) == 0:
    print("\n[+] SUCESSO! O lembrete nao foi re-enviado porque ja foi reconhecido.")
else:
    print("\n[-] FALHA! O lembrete persistiu indevidamente.")
    
# Limpando banco
conn = sqlite3.connect(db_path)
conn.cursor().execute('DELETE FROM reminders WHERE joomla_uid = 9999')
conn.commit()
conn.close()
