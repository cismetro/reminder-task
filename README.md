# STR-ReminderTask

Sistema de lembretes inteligentes com integração ao Joomla ACL.
Porta padrão: **5009** — `http://192.168.92.252:5009/`

---

## Estrutura

```
STR-ReminderTask/
├── app.py                  # Aplicação Flask principal
├── requirements.txt        # Dependências Python
├── .env.example            # Template de configuração
├── logs/                   # Logs de execução
├── static/
│   ├── css/style.css       # Estilo completo (dark theme)
│   ├── js/app.js           # Frontend: WebSocket, som, toast, calendário
│   └── img/
└── templates/
    ├── base.html           # Layout base com sidebar
    ├── login.html          # Tela de login Joomla
    ├── dashboard.html      # Dashboard (lista / board / calendário)
    ├── reminder_form.html  # Formulário criar/editar lembrete
    └── email_reminder.html # Template de e-mail
```

---

## Instalação

```bash
# 1. Criar ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 2. Instalar dependências
pip install -r requirements.txt

# Se usar autenticação bcrypt (Joomla 5):
pip install bcrypt

# 3. Configurar
copy .env.example .env
# Edite .env com suas credenciais Joomla e SMTP

# 4. Iniciar
python app.py
```

Acesse: http://192.168.92.252:5009/

---

## Integração com Joomla ACL

O serviço autentica usuários **diretamente no banco MySQL do Joomla**:

- Tabelas usadas: `{prefix}_users`, `{prefix}_user_usergroup_map`, `{prefix}_usergroups`
- Suporta hash **bcrypt** (Joomla 5) e **MD5:salt** (Joomla legado)
- Grupos do usuário são carregados na sessão (`session.joomla_groups`)
- Prefixo configurável via `JOOMLA_TABLE_PREFIX` no `.env`

---

## Funcionalidades

| Funcionalidade | Detalhe |
|---|---|
| Autenticação | Via banco Joomla (sem cadastro próprio) |
| Criação de lembretes | Título, descrição, categoria, prioridade, cor |
| Agendamento | Data/hora + antecedência configurável (1–120 min) |
| Recorrência | Diária, semanal, mensal, personalizada (N dias) |
| Notificações | Toast visual + som + e-mail + push (browser) |
| Snooze | Adiar por 5, 10, 30 ou 60 minutos |
| Visualizações | Lista · Quadro (Kanban) · Calendário mensal |
| Ordenação | Por data · prioridade · categoria |
| Filtro | Por categoria |
| Exportação | CSV · Excel (.xlsx) · PDF |
| Logs | `logs/str_reminder.log` |

---

## Configuração SMTP (Gmail)

1. Ative "Senhas de app" no Google Account
2. No `.env`: `SMTP_USER`, `SMTP_PASS` = senha de app (16 chars)

---

## Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `SECRET_KEY` | — | Chave de sessão Flask |
| `DATABASE_URI` | SQLite local | URI do banco da aplicação |
| `JOOMLA_DB_*` | localhost | Acesso ao banco Joomla |
| `JOOMLA_TABLE_PREFIX` | `jos_` | Prefixo das tabelas Joomla |
| `SMTP_*` | — | Credenciais de e-mail |
| `NOTIFY_MINUTES_BEFORE` | `15` | Antecedência padrão de notificação |

---

## Tecnologias

- Python 3.12 · Flask 3 · Flask-SocketIO · APScheduler
- SQLAlchemy (SQLite/MySQL) · PyMySQL
- openpyxl · ReportLab · smtplib
- Socket.IO · Web Audio API · Notification API



Sim, você precisa reiniciar o serviço do Python (reminder-task)! Como o .env foi alterado e o venv recriado, as novas informações (e os novos pacotes) só serão carregadas quando você parar e rodar o Python novamente. Ao reiniciar só o WAMP, o Python não recarrega.

Notei nos logs que você tentou fazer login manual, mas o serviço falhou com ModuleNotFoundError: No module named 'bcrypt', porque no novo venv ele estava sem esse pacote. Eu já instalei o bcrypt e as demais dependências para você no seu novo venv.

Para testar o SSO: Modifiquei o auth_service.py para ele também logar na porta de DEBUG quais cookies ele está recebendo. Feche todos os processos do Python, inicie o reminder-task novamente e tente o login:

Faça login no Joomla através do IP http://192.168.76.172/.
Acesse o Flask pelo mesmo IP: http://192.168.76.172:5009/.
Se ainda assim não reconhecer o usuário, por favor me avise! Daí eu consulto os logs gerados para ver se o navegador está ou não enviando o cookie do Joomla para o Flask.