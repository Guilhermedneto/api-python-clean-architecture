from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from ...Domain.Entities.usuario import Usuario
from ..Commands.usuario_commands import CriarUsuarioCommand, AtualizarUsuarioCommand, DeletarUsuarioCommand
from ..Queries.usuario_queries import ObterUsuarioPorIdQuery, ObterUsuarioPorEmailQuery, ObterTodosUsuariosQuery


class IUsuarioService(ABC):
    """
    Interface do serviço de aplicação para usuários.
    
    Define os contratos para operações de negócio relacionadas aos usuários.
    Esta interface permite múltiplas implementações e facilita testes unitários.
    """
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    async def obter_usuario_por_id(self, query: ObterUsuarioPorIdQuery) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu ID.
        
        Args:
            query: Query com o ID do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None
        """
        pass
    
    @abstractmethod
    async def obter_usuario_por_email(self, query: ObterUsuarioPorEmailQuery) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu email.
        
        Args:
            query: Query com o email do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None
        """
        pass
    
    @abstractmethod
    async def obter_todos_usuarios(self, query: ObterTodosUsuariosQuery) -> List[Usuario]:
        """
        Obtém todos os usuários com paginação.
        
        Args:
            query: Query com parâmetros de paginação
            
        Returns:
            List[Usuario]: Lista de usuários
        """
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    async def deletar_usuario(self, command: DeletarUsuarioCommand) -> bool:
        """
        Deleta um usuário.
        
        Args:
            command: Comando com o ID do usuário a ser deletado
            
        Returns:
            bool: True se o usuário foi deletado, False se não existia
        """
        pass
    
    @abstractmethod
    async def verificar_email_disponivel(self, email: str, excluir_id: Optional[UUID] = None) -> bool:
        """
        Verifica se um email está disponível para uso.
        
        Args:
            email: O email a ser verificado
            excluir_id: ID a ser excluído da verificação (útil para atualizações)
            
        Returns:
            bool: True se o email está disponível, False se já está em uso
        """
        pass