from flask import Flask
from flask_wtf.csrf import CSRFProtect

def create_app():
    app = Flask(__name__)
    
    # Konfigurera app
    app.config['SECRET_KEY'] = 'dev'  # Ändra detta i produktion
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max filstorlek
    
    # Aktivera CSRF-skydd
    csrf = CSRFProtect()
    csrf.init_app(app)
    
    # Registrera routes
    from app.routes import main
    app.register_blueprint(main)
    
    return app 