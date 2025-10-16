from dataclasses import dataclass
from ..Exceptions.usuario_exceptions import IdadeInvalidaException


@dataclass(frozen=True)
class Idade:
    """
    Value Object representando uma idade válida.
    
    Attributes:
        value: O valor da idade (deve ser >= 0 e <= 150)
    """
    value: int
    
    def __post_init__(self):
        """Valida a idade após a inicialização."""
        if not isinstance(self.value, int):
            raise IdadeInvalidaException(self.value, "idade deve ser um número inteiro")
        
        if self.value < 0:
            raise IdadeInvalidaException(self.value, "idade não pode ser negativa")
        
        if self.value > 150:
            raise IdadeInvalidaException(self.value, "idade não pode ser maior que 150 anos")
    
    def is_adulto(self) -> bool:
        """Verifica se a pessoa é adulta (>= 18 anos)."""
        return self.value >= 18
    
    def is_idoso(self) -> bool:
        """Verifica se a pessoa é idosa (>= 60 anos)."""
        return self.value >= 60
    
    def is_menor(self) -> bool:
        """Verifica se a pessoa é menor de idade (< 18 anos)."""
        return self.value < 18
    
    def __str__(self) -> str:
        return str(self.value)
    
    def __repr__(self) -> str:
        return f"Idade({self.value})"