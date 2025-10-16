from typing import List, Optional
from uuid import UUID
from ...Domain.Entities.usuario import Usuario
from ...Domain.Repositories.iusuario_repository import IUsuarioRepository
from ..Commands.usuario_commands import CriarUsuarioCommand, AtualizarUsuarioCommand, DeletarUsuarioCommand
from ..Queries.usuario_queries import ObterUsuarioPorIdQuery, ObterUsuarioPorEmailQuery, ObterTodosUsuariosQuery
from ..Interfaces.iusuario_service import IUsuarioService


class UsuarioService(IUsuarioService):
    """
    Serviço de aplicação para gerenciar usuários.
    
    Esta classe coordena as operações de negócio relacionadas aos usuários,
    utilizando o padrão Command/Query Responsibility Segregation (CQRS).
    """
    
    def __init__(self, usuario_repository: IUsuarioRepository):
        """
        Inicializa o serviço com o repositório de usuários.
        
        Args:
            usuario_repository: Repositório para persistência de usuários
        """
        self._usuario_repository = usuario_repository
    
    async def criar_usuario(self, command: CriarUsuarioCommand) -> Usuario:
        """
        Cria um novo usuário.
        
        Args:
            command: Comando com os dados do usuário a ser criado
            
        Returns:
            Usuario: O usuário criado
            
        Raises:
            ValueError: Se os dados forem inválidos ou o email já existir
        """
        # Valida se o email já existe
        usuario_existente = await self._usuario_repository.obter_por_email(command.email)
        if usuario_existente:
            from ...Domain.Exceptions.usuario_exceptions import EmailJaExisteException
            raise EmailJaExisteException(command.email, usuario_existente.id)
        
        # Cria a entidade usuário (validações são feitas no construtor)
        novo_usuario = Usuario(
            nome=command.nome,
            email=command.email,
            idade=command.idade
        )
        
        # Persiste o usuário
        return await self._usuario_repository.criar(novo_usuario)
    
    async def obter_usuario_por_id(self, query: ObterUsuarioPorIdQuery) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu ID.
        
        Args:
            query: Query com o ID do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None
        """
        return await self._usuario_repository.obter_por_id(query.id)
    
    async def obter_usuario_por_email(self, query: ObterUsuarioPorEmailQuery) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu email.
        
        Args:
            query: Query com o email do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None
        """
        return await self._usuario_repository.obter_por_email(query.email)
    
    async def obter_todos_usuarios(self, query: ObterTodosUsuariosQuery) -> List[Usuario]:
        """
        Obtém todos os usuários com paginação.
        
        Args:
            query: Query com parâmetros de paginação
            
        Returns:
            List[Usuario]: Lista de usuários
        """
        # Valida parâmetros de paginação
        skip = max(0, query.skip)
        limit = max(1, min(query.limit, 1000))  # Máximo de 1000 registros por página
        
        query.skip = skip
        query.limit = limit
        
        return await self._usuario_repository.obter_todos(skip, limit)
    
    async def atualizar_usuario(self, command: AtualizarUsuarioCommand) -> Usuario:
        """
        Atualiza um usuário existente.
        
        Args:
            command: Comando com os dados a serem atualizados
            
        Returns:
            Usuario: O usuário atualizado
            
        Raises:
            ValueError: Se o usuário não existir ou os dados forem inválidos
        """
        # Busca o usuário existente
        usuario_existente = await self._usuario_repository.obter_por_id(command.id)
        if not usuario_existente:
            from ...Domain.Exceptions.usuario_exceptions import UsuarioNotFoundException
            raise UsuarioNotFoundException(str(command.id), "ID")
        
        # Verifica se o novo email já existe em outro usuário
        if command.email:
            outro_usuario = await self._usuario_repository.obter_por_email(command.email)
            if outro_usuario and outro_usuario.id != command.id:
                from ...Domain.Exceptions.usuario_exceptions import EmailJaExisteException
                raise EmailJaExisteException(command.email, outro_usuario.id)
        
        # Atualiza apenas os campos fornecidos
        if command.nome is not None:
            usuario_existente.atualizar_dados(nome=command.nome)
        
        if command.email is not None:
            usuario_existente.atualizar_dados(email=command.email)
        
        if command.idade is not None:
            usuario_existente.atualizar_dados(idade=command.idade)
        
        # Persiste as alterações
        return await self._usuario_repository.atualizar(usuario_existente)
    
    async def deletar_usuario(self, command: DeletarUsuarioCommand) -> bool:
        """
        Deleta um usuário.
        
        Args:
            command: Comando com o ID do usuário a ser deletado
            
        Returns:
            bool: True se o usuário foi deletado, False se não existia
        """
        return await self._usuario_repository.deletar(command.id)
    
    async def verificar_email_disponivel(self, email: str, excluir_id: Optional[UUID] = None) -> bool:
        """
        Verifica se um email está disponível para uso.
        
        Args:
            email: O email a ser verificado
            excluir_id: ID a ser excluído da verificação (útil para atualizações)
            
        Returns:
            bool: True se o email está disponível, False se já está em uso
        """
        existe = await self._usuario_repository.existe_email(email, excluir_id)
        return not existe