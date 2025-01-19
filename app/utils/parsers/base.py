from abc import ABC, abstractmethod
from typing import List, Dict, Any
import os

class BaseParser(ABC):
    """Basklass för alla filparsers."""
    
    def __init__(self, file_path: str):
        """
        Initierar parsern med en filsökväg.
        
        Args:
            file_path (str): Sökväg till filen som ska parsas
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Filen {file_path} hittades inte")
        self.file_path = file_path
    
    @abstractmethod
    def extract_text(self) -> str:
        """
        Extraherar text från filen.
        
        Returns:
            str: Extraherad text
        """
        pass
    
    @abstractmethod
    def get_metadata(self) -> Dict[str, Any]:
        """
        Hämtar metadata från filen.
        
        Returns:
            Dict[str, Any]: Filens metadata
        """
        pass
    
    def cleanup(self) -> None:
        """Rensar eventuella temporära filer."""
        pass 