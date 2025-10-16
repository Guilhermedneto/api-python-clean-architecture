from dataclasses import dataclass
from uuid import UUID
from typing import Optional


@dataclass
class CriarUsuarioCommand:
    """
    Comando para criar um novo usuário.
    
    Attributes:
        nome: Nome completo do usuário
        email: Endereço de email do usuário
        idade: Idade do usuário em anos
    """
    nome: str
    email: str
    idade: int


@dataclass
class AtualizarUsuarioCommand:
    """
    Comando para atualizar um usuário existente.
    
    Attributes:
        id: ID do usuário a ser atualizado
        nome: Novo nome (opcional)
        email: Novo email (opcional)
        idade: Nova idade (opcional)
    """
    id: UUID
    nome: Optional[str] = None
    email: Optional[str] = None
    idade: Optional[int] = None


@dataclass
class DeletarUsuarioCommand:
    """
    Comando para deletar um usuário.
    
    Attributes:
        id: ID do usuário a ser deletado
    """
    id: UUID