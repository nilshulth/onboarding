from typing import Dict, Any
import pandas as pd
import numpy as np
from .base import BaseParser

class ExcelParser(BaseParser):
    """Parser för Excel-filer (xlsx, xls)."""
    
    def extract_text(self) -> str:
        """
        Extraherar text från Excel-filen.
        
        Returns:
            str: Innehållet i Excel-filen som text
        """
        # Läs alla ark i Excel-filen
        dfs = pd.read_excel(self.file_path, sheet_name=None)
        
        # Sammanställ text från alla ark
        text_parts = []
        for sheet_name, df in dfs.items():
            text_parts.append(f"=== Ark: {sheet_name} ===\n")
            
            # Hantera tomma celler och NaN-värden
            df = df.replace({np.nan: '', 'nan': '', 'NaN': ''})
            
            # Konvertera alla kolumner till string och ersätt tomma strängar med '-'
            df = df.astype(str)
            df = df.replace({'': '-'})
            
            # Lägg till kolumnnamn
            text_parts.append("Kolumner: " + ", ".join(df.columns) + "\n")
            
            # Lägg till data
            text_parts.append(df.to_string(index=False))
            text_parts.append("\n\n")
        
        return "\n".join(text_parts)
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Hämtar metadata för Excel-filen.
        
        Returns:
            Dict[str, Any]: Metadata som arknamn och antal rader
        """
        excel_file = pd.ExcelFile(self.file_path)
        sheet_info = {}
        
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_file, sheet_name)
            # Räkna faktiska datarader (exkludera helt tomma rader)
            non_empty_rows = df.dropna(how='all').shape[0]
            sheet_info[sheet_name] = {
                'rows': non_empty_rows,
                'columns': len(df.columns),
                'empty_rows': len(df) - non_empty_rows
            }
        
        return {
            'type': 'excel',
            'sheets': sheet_info,
            'total_sheets': len(sheet_info)
        } 