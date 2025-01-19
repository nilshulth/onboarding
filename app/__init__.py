from flask import Flask
from flask_wtf.csrf import CSRFProtect
from .config import Config

def create_app():
    app = Flask(__name__)
    
    # Ladda konfiguration
    app.config.from_object(Config)
    
    # Aktivera CSRF-skydd
    csrf = CSRFProtect()
    csrf.init_app(app)
    
    # Registrera routes
    from app.routes import main
    app.register_blueprint(main)
    
    return app 