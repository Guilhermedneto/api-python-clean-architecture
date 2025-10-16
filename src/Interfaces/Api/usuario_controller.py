from fastapi import APIRouter, HTTPException, status, Query
from uuid import UUID
from typing import List, Optional
from ...Application.Services.usuario_service import UsuarioService
from ...Application.Commands.usuario_commands import CriarUsuarioCommand, AtualizarUsuarioCommand, DeletarUsuarioCommand
from ...Application.Queries.usuario_queries import ObterUsuarioPorIdQuery, ObterUsuarioPorEmailQuery, ObterTodosUsuariosQuery
from ...Domain.Entities.usuario import Usuario
from ...Shared.Security.input_sanitizer import InputSanitizer
from .models import CriarUsuarioRequest, AtualizarUsuarioRequest, UsuarioResponse, UsuarioListResponse, ErrorResponse


class UsuarioController:
    """
    Controller responsável pelos endpoints relacionados aos usuários.
    """
    
    def __init__(self, usuario_service: UsuarioService):
        """
        Inicializa o controller com o serviço de usuários.
        
        Args:
            usuario_service: Serviço de aplicação para usuários
        """
        self.usuario_service = usuario_service
        self.router = APIRouter(prefix="/usuarios", tags=["usuarios"])
        self._setup_routes()
    
    def _setup_routes(self):
        """Configura todas as rotas do controller."""
        
        @self.router.post(
            "/",
            response_model=UsuarioResponse,
            status_code=status.HTTP_201_CREATED,
            summary="Criar usuário",
            description="Cria um novo usuário no sistema",
            responses={
                201: {"description": "Usuário criado com sucesso"},
                400: {"model": ErrorResponse, "description": "Dados inválidos"},
                409: {"model": ErrorResponse, "description": "Email já existe"}
            }
        )
        async def criar_usuario(request: CriarUsuarioRequest):
            print(f"🎯 DEBUG: Função criar_usuario chamada! Request: {request}")
            
            # Sanitiza as entradas para prevenir ataques
            nome_limpo = InputSanitizer.sanitize_name(request.nome)
            email_limpo = InputSanitizer.sanitize_email(str(request.email))
            idade_limpa = InputSanitizer.validate_age(request.idade)
            
            # As exceções de domínio são capturadas pelos exception handlers globais
            command = CriarUsuarioCommand(
                nome=nome_limpo,
                email=email_limpo,
                idade=idade_limpa
            )
            usuario = await self.usuario_service.criar_usuario(command)
            return self._usuario_to_response(usuario)
        
        @self.router.get(
            "/",
            response_model=UsuarioListResponse,
            summary="Listar usuários",
            description="Obtém todos os usuários com paginação",
            responses={
                200: {"description": "Lista de usuários"}
            }
        )
        async def listar_usuarios(
            skip: int = Query(0, ge=0, description="Número de registros a pular"),
            limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros")
        ):
            # As exceções são tratadas pelos exception handlers globais
            query = ObterTodosUsuariosQuery(skip=skip, limit=limit)
            usuarios = await self.usuario_service.obter_todos_usuarios(query)
            
            return UsuarioListResponse(
                usuarios=[self._usuario_to_response(usuario) for usuario in usuarios],
                total=len(usuarios),
                skip=skip,
                limit=limit
            )
        
        @self.router.get(
            "/{usuario_id}",
            response_model=UsuarioResponse,
            summary="Obter usuário por ID",
            description="Obtém um usuário específico pelo seu ID",
            responses={
                200: {"description": "Usuário encontrado"},
                404: {"model": ErrorResponse, "description": "Usuário não encontrado"}
            }
        )
        async def obter_usuario_por_id(usuario_id: UUID):
            # As exceções são tratadas pelos exception handlers globais
            query = ObterUsuarioPorIdQuery(id=usuario_id)
            usuario = await self.usuario_service.obter_usuario_por_id(query)
            
            if not usuario:
                from ...Domain.Exceptions.usuario_exceptions import UsuarioNotFoundException
                raise UsuarioNotFoundException(str(usuario_id), "ID")
            
            return self._usuario_to_response(usuario)
        
        @self.router.get(
            "/email/{email}",
            response_model=UsuarioResponse,
            summary="Obter usuário por email",
            description="Obtém um usuário específico pelo seu email",
            responses={
                200: {"description": "Usuário encontrado"},
                404: {"model": ErrorResponse, "description": "Usuário não encontrado"}
            }
        )
        async def obter_usuario_por_email(email: str):
            # As exceções são tratadas pelos exception handlers globais  
            query = ObterUsuarioPorEmailQuery(email=email)
            usuario = await self.usuario_service.obter_usuario_por_email(query)
            
            if not usuario:
                from ...Domain.Exceptions.usuario_exceptions import UsuarioNotFoundException
                raise UsuarioNotFoundException(email, "e-mail")
            
            return self._usuario_to_response(usuario)
        
        @self.router.put(
            "/{usuario_id}",
            response_model=UsuarioResponse,
            summary="Atualizar usuário",
            description="Atualiza os dados de um usuário existente",
            responses={
                200: {"description": "Usuário atualizado com sucesso"},
                400: {"model": ErrorResponse, "description": "Dados inválidos"},
                404: {"model": ErrorResponse, "description": "Usuário não encontrado"},
                409: {"model": ErrorResponse, "description": "Email já existe"}
            }
        )
        async def atualizar_usuario(usuario_id: UUID, request: AtualizarUsuarioRequest):
            # Sanitiza as entradas
            nome_limpo = InputSanitizer.sanitize_name(request.nome) if request.nome else None
            email_limpo = InputSanitizer.sanitize_email(str(request.email)) if request.email else None
            idade_limpa = InputSanitizer.validate_age(request.idade) if request.idade is not None else None
            
            # As exceções são tratadas pelos exception handlers globais
            command = AtualizarUsuarioCommand(
                id=usuario_id,
                nome=nome_limpo,
                email=email_limpo,
                idade=idade_limpa
            )
            usuario = await self.usuario_service.atualizar_usuario(command)
            return self._usuario_to_response(usuario)
        
        @self.router.delete(
            "/{usuario_id}",
            status_code=status.HTTP_204_NO_CONTENT,
            summary="Deletar usuário",
            description="Remove um usuário do sistema",
            responses={
                204: {"description": "Usuário deletado com sucesso"},
                404: {"model": ErrorResponse, "description": "Usuário não encontrado"}
            }
        )
        async def deletar_usuario(usuario_id: UUID):
            # As exceções são tratadas pelos exception handlers globais
            command = DeletarUsuarioCommand(id=usuario_id)
            deletado = await self.usuario_service.deletar_usuario(command)
            
            if not deletado:
                from ...Domain.Exceptions.usuario_exceptions import UsuarioNotFoundException
                raise UsuarioNotFoundException(str(usuario_id), "ID")
            
            # FastAPI retorna 204 automaticamente quando não há return
    
    def _usuario_to_response(self, usuario: Usuario) -> UsuarioResponse:
        """
        Converte uma entidade Usuario para UsuarioResponse.
        
        Args:
            usuario: A entidade Usuario
            
        Returns:
            UsuarioResponse: O modelo de resposta
        """
        return UsuarioResponse(
            id=usuario.id,
            nome=usuario.nome,
            email=usuario.email.value,
            idade=usuario.idade.value,
            is_adulto=usuario.is_adulto(),
            is_idoso=usuario.is_idoso()
        )