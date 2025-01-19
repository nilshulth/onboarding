import os
import uuid
from typing import List, Dict, Any, Tuple
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
from .parsers import create_parser
from ..config import Config

class FileHandler:
    """Hanterar filuppladdningar och parsning."""
    
    def __init__(self):
        """Initierar FileHandler och skapar uppladdningsmappen om den inte finns."""
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    
    def allowed_file(self, filename: str) -> Tuple[bool, str]:
        """
        Kontrollerar om filen är av tillåten typ.
        
        Args:
            filename (str): Filnamnet att kontrollera
        
        Returns:
            Tuple[bool, str]: (är tillåten, filtyp)
        """
        extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        
        for file_type, extensions in Config.ALLOWED_EXTENSIONS.items():
            if extension in extensions:
                return True, file_type
        
        return False, ''
    
    def save_file(self, file) -> Tuple[str, str]:
        """
        Sparar en uppladdad fil.
        
        Args:
            file: FileStorage-objekt från Flask
        
        Returns:
            Tuple[str, str]: (filsökväg, filtyp)
        
        Raises:
            ValueError: Om filen inte är tillåten
        """
        filename = secure_filename(file.filename)
        allowed, file_type = self.allowed_file(filename)
        
        if not allowed:
            raise ValueError(f"Filtypen för {filename} stöds inte")
        
        # Generera unikt filnamn
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
        
        file.save(file_path)
        return file_path, file_type
    
    def process_file(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """
        Processar en fil och extraherar text och metadata.
        
        Args:
            file_path (str): Sökväg till filen
            file_type (str): Typ av fil
        
        Returns:
            Dict[str, Any]: Extraherad text och metadata
        """
        parser = create_parser(file_path, file_type)
        
        return {
            'text': parser.extract_text(),
            'metadata': parser.get_metadata()
        }
    
    def cleanup_old_files(self):
        """Rensar gamla uppladdade filer."""
        cutoff = datetime.now() - timedelta(hours=Config.UPLOAD_CLEANUP_HOURS)
        
        for filename in os.listdir(Config.UPLOAD_FOLDER):
            file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
            if os.path.getctime(file_path) < cutoff.timestamp():
                try:
                    os.remove(file_path)
                except OSError:
                    pass  # Ignorera fel vid borttagning 