"""
Data Validation Utilities
Validates expense data before processing
"""

import re
from datetime import datetime

class DataValidator:
    """Validates expense data input"""
    
    def validate_expense_data(self, descricao, valor, parcelado, parcelas, mes_compra):
        """
        Validate all expense data fields
        
        Returns:
            dict: {'valid': bool, 'error': str}
        """
        # Validate description
        result = self._validate_description(descricao)
        if not result['valid']:
            return result
        
        # Validate value
        result = self._validate_value(valor)
        if not result['valid']:
            return result
        
        # Validate parcelado
        result = self._validate_parcelado(parcelado)
        if not result['valid']:
            return result
        
        # Validate parcelas
        result = self._validate_parcelas(parcelas, parcelado)
        if not result['valid']:
            return result
        
        # Validate month
        result = self._validate_month(mes_compra)
        if not result['valid']:
            return result
        
        return {'valid': True, 'error': None}
    
    def _validate_description(self, descricao):
        """Validate expense description"""
        if not descricao or not descricao.strip():
            return {'valid': False, 'error': 'Descrição não pode estar vazia'}
        
        if len(descricao.strip()) < 2:
            return {'valid': False, 'error': 'Descrição deve ter pelo menos 2 caracteres'}
        
        if len(descricao.strip()) > 100:
            return {'valid': False, 'error': 'Descrição deve ter no máximo 100 caracteres'}
        
        return {'valid': True, 'error': None}
    
    def _validate_value(self, valor):
        """Validate expense value"""
        if not valor or not valor.strip():
            return {'valid': False, 'error': 'Valor não pode estar vazio'}
        
        # Clean value for validation
        valor_clean = re.sub(r'[R$\s]', '', valor)
        valor_clean = valor_clean.replace(',', '.')
        
        try:
            valor_float = float(valor_clean)
            if valor_float <= 0:
                return {'valid': False, 'error': 'Valor deve ser maior que zero'}
            if valor_float > 999999.99:
                return {'valid': False, 'error': 'Valor muito alto (máximo: R$ 999.999,99)'}
        except ValueError:
            return {'valid': False, 'error': 'Formato de valor inválido. Use formato como: 200,00 ou 200.00'}
        
        return {'valid': True, 'error': None}
    
    def _validate_parcelado(self, parcelado):
        """Validate parcelado field"""
        if not parcelado or not parcelado.strip():
            return {'valid': False, 'error': 'Campo "parcelado" não pode estar vazio'}
        
        parcelado_lower = parcelado.lower().strip()
        valid_values = ['sim', 's', 'yes', 'y', 'não', 'nao', 'no', 'n']
        
        if parcelado_lower not in valid_values:
            return {'valid': False, 'error': 'Campo "parcelado" deve ser: sim ou não'}
        
        return {'valid': True, 'error': None}
    
    def _validate_parcelas(self, parcelas, parcelado):
        """Validate number of installments"""
        if not isinstance(parcelas, int):
            try:
                parcelas = int(parcelas)
            except (ValueError, TypeError):
                return {'valid': False, 'error': 'Número de parcelas deve ser um número inteiro'}
        
        if parcelas < 0:
            return {'valid': False, 'error': 'Número de parcelas não pode ser negativo'}
        
        if parcelas > 999:
            return {'valid': False, 'error': 'Número de parcelas muito alto (máximo: 999)'}
        
        # Check consistency with parcelado field
        parcelado_lower = parcelado.lower().strip()
        is_parcelado = parcelado_lower in ['sim', 's', 'yes', 'y']
        
        if is_parcelado and parcelas == 0:
            return {'valid': False, 'error': 'Se a despesa é parcelada, o número de parcelas deve ser maior que 0'}
        
        if not is_parcelado and parcelas > 0:
            return {'valid': False, 'error': 'Se a despesa não é parcelada, o número de parcelas deve ser 0'}
        
        return {'valid': True, 'error': None}
    
    def _validate_month(self, mes_compra):
        """Validate purchase month format and value"""
        if not mes_compra or not mes_compra.strip():
            return {'valid': False, 'error': 'Mês da compra não pode estar vazio'}
        
        # Check format YYYY-MM
        if not re.match(r'^\d{4}-\d{2}$', mes_compra):
            return {'valid': False, 'error': 'Formato do mês deve ser YYYY-MM (ex: 2025-09)'}
        
        try:
            year, month = mes_compra.split('-')
            year, month = int(year), int(month)
            
            if month < 1 or month > 12:
                return {'valid': False, 'error': 'Mês deve estar entre 01 e 12'}
            
            if year < 2020 or year > 2030:
                return {'valid': False, 'error': 'Ano deve estar entre 2020 e 2030'}
            
            # Check if date is not too far in the future
            current_date = datetime.now()
            current_year = current_date.year
            current_month = current_date.month
            
            if year > current_year + 1:
                return {'valid': False, 'error': 'Ano não pode ser mais de 1 ano no futuro'}
            
            if year == current_year + 1 and month > current_month:
                return {'valid': False, 'error': 'Data muito distante no futuro'}
                
        except ValueError:
            return {'valid': False, 'error': 'Formato do mês inválido'}
        
        return {'valid': True, 'error': None}
