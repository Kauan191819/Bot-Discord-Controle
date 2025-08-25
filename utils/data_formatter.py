"""
Data Formatter Utilities
Handles formatting of expense data for Google Sheets
"""

import re
from datetime import datetime

class DataFormatter:
    """Formats expense data for Google Sheets integration"""
    
    def format_expense_data(self, descricao, valor, parcelado, parcelas, mes_compra):
        """
        Format expense data for Google Sheets
        
        Args:
            descricao (str): Expense description
            valor (str): Total value as string
            parcelado (str): Whether it's installment (sim/não)
            parcelas (int): Number of installments
            mes_compra (str): Purchase month (YYYY-MM)
            
        Returns:
            dict: Formatted data ready for Google Sheets
        """
        return {
            'descricao': self._format_description(descricao),
            'valor': self._format_currency(valor),
            'parcelado': self._format_boolean(parcelado),
            'parcelas': self._format_installments(parcelas, parcelado),
            'mes_compra': self._format_month(mes_compra)
        }
    
    def _format_description(self, descricao):
        """Format description field"""
        return descricao.strip().title()
    
    def _format_currency(self, valor):
        """
        Format currency value to decimal format
        Converts from '200,00' or '200.00' to '200.00'
        """
        # Remove any spaces and currency symbols
        valor_clean = re.sub(r'[R$\s]', '', valor)
        
        # Replace comma with dot for decimal separator
        valor_clean = valor_clean.replace(',', '.')
        
        # Ensure it's a valid number
        try:
            valor_float = float(valor_clean)
            return f"{valor_float:.2f}"
        except ValueError:
            raise ValueError(f"Valor inválido: {valor}")
    
    def _format_boolean(self, parcelado):
        """Convert 'sim'/'não' to boolean"""
        parcelado_lower = parcelado.lower().strip()
        
        if parcelado_lower in ['sim', 's', 'yes', 'y', '1', 'true']:
            return True
        elif parcelado_lower in ['não', 'nao', 'no', 'n', '0', 'false']:
            return False
        else:
            raise ValueError(f"Valor inválido para parcelado: {parcelado}")
    
    def _format_installments(self, parcelas, parcelado):
        """Format installments number based on parcelado status"""
        parcelado_bool = self._format_boolean(parcelado)
        
        if not parcelado_bool:
            return 0
        else:
            if parcelas <= 0:
                raise ValueError("Número de parcelas deve ser maior que 0 quando parcelado = sim")
            return parcelas
    
    def _format_month(self, mes_compra):
        """
        Validate and format month (YYYY-MM)
        """
        # Check format
        if not re.match(r'^\d{4}-\d{2}$', mes_compra):
            raise ValueError("Formato do mês deve ser YYYY-MM (ex: 2025-09)")
        
        # Validate if it's a valid date
        try:
            year, month = mes_compra.split('-')
            year, month = int(year), int(month)
            
            if month < 1 or month > 12:
                raise ValueError("Mês deve estar entre 01 e 12")
            
            if year < 2020 or year > 2030:
                raise ValueError("Ano deve estar entre 2020 e 2030")
                
            return mes_compra
            
        except ValueError as e:
            if "invalid literal" in str(e):
                raise ValueError("Formato do mês inválido. Use YYYY-MM")
            raise e
    
    def format_for_sheets_columns(self, formatted_data):
        """
        Format data specifically for Google Sheets columns B, C, D, E, F
        
        Returns:
            dict: Data mapped to column letters
        """
        return {
            'B': formatted_data['descricao'],           # Descrição
            'C': formatted_data['valor'],               # Valor Total
            'D': 'Sim' if formatted_data['parcelado'] else 'Não',  # Parcelado?
            'E': str(formatted_data['parcelas']),       # Nº Parcelas
            'F': formatted_data['mes_compra']           # Mês Compra
        }
