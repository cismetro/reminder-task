from .auth import auth_bp
from .dashboard import dashboard_bp
from .reminders import reminders_bp

def init_app(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(reminders_bp)
