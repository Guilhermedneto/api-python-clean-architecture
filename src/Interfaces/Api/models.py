from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from typing import Optional


class CriarUsuarioRequest(BaseModel):
    """
    Modelo de request para criar um usuário.
    """
    nome: str = Field(..., min_length=1, max_length=200, description="Nome completo do usuário")
    email: EmailStr = Field(..., description="Endereço de email válido")
    idade: int = Field(..., ge=0, le=150, description="Idade entre 0 e 150 anos")
    
    class Config:
        json_schema_extra = {
            "example": {
                "nome": "João Silva",
                "email": "joao.silva@email.com",
                "idade": 30
            }
        }


class AtualizarUsuarioRequest(BaseModel):
    """
    Modelo de request para atualizar um usuário.
    """
    nome: Optional[str] = Field(None, min_length=1, max_length=200, description="Novo nome do usuário")
    email: Optional[EmailStr] = Field(None, description="Novo endereço de email")
    idade: Optional[int] = Field(None, ge=0, le=150, description="Nova idade entre 0 e 150 anos")
    
    class Config:
        json_schema_extra = {
            "example": {
                "nome": "João Silva Santos",
                "email": "joao.santos@email.com",
                "idade": 31
            }
        }


class UsuarioResponse(BaseModel):
    """
    Modelo de resposta com dados do usuário.
    """
    id: UUID = Field(..., description="ID único do usuário")
    nome: str = Field(..., description="Nome completo do usuário")
    email: str = Field(..., description="Endereço de email do usuário")
    idade: int = Field(..., description="Idade do usuário")
    is_adulto: bool = Field(..., description="Indica se o usuário é adulto (>=18 anos)")
    is_idoso: bool = Field(..., description="Indica se o usuário é idoso (>=60 anos)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "nome": "João Silva",
                "email": "joao.silva@email.com",
                "idade": 30,
                "is_adulto": True,
                "is_idoso": False
            }
        }


class UsuarioListResponse(BaseModel):
    """
    Modelo de resposta para lista de usuários.
    """
    usuarios: list[UsuarioResponse] = Field(..., description="Lista de usuários")
    total: int = Field(..., description="Total de usuários retornados")
    skip: int = Field(..., description="Número de registros pulados")
    limit: int = Field(..., description="Limite de registros por página")
    
    class Config:
        json_schema_extra = {
            "example": {
                "usuarios": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "nome": "João Silva",
                        "email": "joao.silva@email.com",
                        "idade": 30,
                        "is_adulto": True,
                        "is_idoso": False
                    }
                ],
                "total": 1,
                "skip": 0,
                "limit": 100
            }
        }


class ErrorResponse(BaseModel):
    """
    Modelo de resposta para erros.
    """
    detail: str = Field(..., description="Descrição do erro")
    
    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Usuário não encontrado"
            }
        }