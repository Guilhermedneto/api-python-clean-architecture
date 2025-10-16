from dataclasses import dataclass
from uuid import UUID
from typing import Optional


@dataclass
class ObterUsuarioPorIdQuery:
    """
    Query para obter um usuário pelo seu ID.
    
    Attributes:
        id: ID do usuário a ser buscado
    """
    id: UUID


@dataclass
class ObterUsuarioPorEmailQuery:
    """
    Query para obter um usuário pelo seu email.
    
    Attributes:
        email: Email do usuário a ser buscado
    """
    email: str


@dataclass
class ObterTodosUsuariosQuery:
    """
    Query para obter todos os usuários com paginação.
    
    Attributes:
        skip: Número de registros a pular (padrão: 0)
        limit: Número máximo de registros a retornar (padrão: 100)
    """
    skip: int = 0
    limit: int = 100