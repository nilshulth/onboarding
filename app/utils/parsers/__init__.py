from .text_parser import TextParser
from .excel_parser import ExcelParser
from .pdf_parser import PDFParser
from .word_parser import WordParser

__all__ = ['TextParser', 'ExcelParser', 'PDFParser', 'WordParser']

# Factory för att skapa rätt parser baserat på filtyp
def create_parser(file_path: str, file_type: str):
    """
    Skapar rätt parser baserat på filtyp.
    
    Args:
        file_path (str): Sökväg till filen
        file_type (str): Filtyp ('text', 'excel', 'pdf', 'word')
    
    Returns:
        BaseParser: En instans av lämplig parser
    
    Raises:
        ValueError: Om filtypen inte stöds
    """
    parsers = {
        'text': TextParser,
        'excel': ExcelParser,
        'pdf': PDFParser,
        'word': WordParser
    }
    
    if file_type not in parsers:
        raise ValueError(f"Filtypen '{file_type}' stöds inte")
    
    return parsers[file_type](file_path) 