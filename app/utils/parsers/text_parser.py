from typing import Dict, Any
import os
from .base import BaseParser

class TextParser(BaseParser):
    """Parser för textfiler (txt, csv, etc)."""
    
    def extract_text(self) -> str:
        """
        Extraherar text från textfilen.
        
        Returns:
            str: Innehållet i textfilen
        """
        with open(self.file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Hämtar metadata för textfilen.
        
        Returns:
            Dict[str, Any]: Metadata som filstorlek och modifieringsdatum
        """
        stats = os.stat(self.file_path)
        return {
            'size': stats.st_size,
            'modified': stats.st_mtime,
            'type': 'text',
            'encoding': 'utf-8'
        } 