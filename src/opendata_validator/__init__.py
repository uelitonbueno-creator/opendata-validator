from .core import valid_cpf, valid_cnpj, valid_cep, validate_csv
__all__ = ['valid_cpf', 'valid_cnpj', 'valid_cep', 'validate_csv']
from .structured import validate_json, validate_xml
__all__ += ['validate_json', 'validate_xml']
