from typing import Dict, Any
from docx import Document
from .base import BaseParser

class WordParser(BaseParser):
    """Parser för Word-filer (docx)."""
    
    def extract_text(self) -> str:
        """
        Extraherar text från Word-filen.
        
        Returns:
            str: Innehållet i Word-filen som text
        """
        doc = Document(self.file_path)
        text_parts = []
        
        # Extrahera text från paragrafer
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        # Extrahera text från tabeller
        for table in doc.tables:
            text_parts.append("\n=== Tabell ===\n")
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                text_parts.append(" | ".join(row_text))
        
        return "\n\n".join(text_parts)
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Hämtar metadata för Word-filen.
        
        Returns:
            Dict[str, Any]: Metadata som antal paragrafer och tabeller
        """
        doc = Document(self.file_path)
        
        return {
            'type': 'word',
            'paragraphs': len(doc.paragraphs),
            'tables': len(doc.tables),
            'sections': len(doc.sections)
        } 