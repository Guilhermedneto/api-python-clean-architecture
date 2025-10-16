import re
from dataclasses import dataclass
from typing import Pattern
from ..Exceptions.usuario_exceptions import EmailInvalidoException


@dataclass(frozen=True)
class Email:
    """
    Value Object representando um endereço de email válido.
    
    Attributes:
        value: O valor do email validado
    """
    value: str
    
    # Padrão regex para validação básica de email
    _EMAIL_PATTERN: Pattern[str] = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    
    def __post_init__(self):
        """Valida o email após a inicialização."""
        if not self.value:
            raise EmailInvalidoException("", "e-mail não pode ser vazio")
        
        if not isinstance(self.value, str):
            raise EmailInvalidoException(str(self.value), "e-mail deve ser uma string")
        
        if not self._EMAIL_PATTERN.match(self.value):
            raise EmailInvalidoException(self.value, "formato de e-mail inválido")
        
        # Normaliza o email para lowercase
        object.__setattr__(self, 'value', self.value.lower())
    
    def get_domain(self) -> str:
        """Retorna o domínio do email."""
        return self.value.split('@')[1]
    
    def get_local_part(self) -> str:
        """Retorna a parte local do email (antes do @)."""
        return self.value.split('@')[0]
    
    def __str__(self) -> str:
        return self.value
    
    def __repr__(self) -> str:
        return f"Email('{self.value}')"