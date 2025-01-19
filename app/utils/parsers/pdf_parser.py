from typing import Dict, Any
import PyPDF2
from .base import BaseParser

class PDFParser(BaseParser):
    """Parser för PDF-filer."""
    
    def extract_text(self) -> str:
        """
        Extraherar text från PDF-filen.
        
        Returns:
            str: Innehållet i PDF-filen som text
        """
        text_parts = []
        
        with open(self.file_path, 'rb') as file:
            # Skapa PDF-läsare
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Extrahera text från varje sida
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text_parts.append(f"=== Sida {page_num + 1} ===\n")
                text_parts.append(page.extract_text())
                text_parts.append("\n\n")
        
        return "\n".join(text_parts)
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Hämtar metadata för PDF-filen.
        
        Returns:
            Dict[str, Any]: Metadata som antal sidor och dokumentinformation
        """
        with open(self.file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            return {
                'type': 'pdf',
                'pages': len(pdf_reader.pages),
                'metadata': pdf_reader.metadata if pdf_reader.metadata else {}
            } 