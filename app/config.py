import os

class Config:
    # Flask-konfiguration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max filstorlek
    
    # Uppladdningsmapp
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app', 'static', 'uploads')
    
    # Tillåtna filtyper
    ALLOWED_EXTENSIONS = {
        'text': {'txt', 'csv', 'md'},
        'excel': {'xlsx', 'xls'},
        'word': {'doc', 'docx'},
        'pdf': {'pdf'}
    }
    
    # Rensa temporära filer äldre än X timmar
    UPLOAD_CLEANUP_HOURS = 24 