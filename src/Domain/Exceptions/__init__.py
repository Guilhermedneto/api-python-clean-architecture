from .base_exception import (
    DomainException, 
    BusinessRuleViolationException, 
    ValidationException,
    DomainEntityNotFoundException,
    DomainEntityAlreadyExistsException
)
from .usuario_exceptions import (
    UsuarioNotFoundException,
    EmailJaExisteException, 
    IdadeInvalidaException,
    EmailInvalidoException,
    NomeInvalidoException
)

__all__ = [
    # Base exceptions
    "DomainException",
    "BusinessRuleViolationException",
    "ValidationException", 
    "DomainEntityNotFoundException",
    "DomainEntityAlreadyExistsException",
    # Usuario specific exceptions
    "UsuarioNotFoundException",
    "EmailJaExisteException",
    "IdadeInvalidaException", 
    "EmailInvalidoException",
    "NomeInvalidoException"
]