from abc import ABC, abstractmethod
from uuid import UUID
from typing import List, Optional
from ..Entities.usuario import Usuario


class IUsuarioRepository(ABC):
    """
    Interface do repositório de usuários.
    Define os contratos para persistência e recuperação de usuários.
    """
    
    @abstractmethod
    async def criar(self, usuario: Usuario) -> Usuario:
        """
        Cria um novo usuário no repositório.
        
        Args:
            usuario: A entidade Usuario a ser criada
            
        Returns:
            Usuario: O usuário criado
            
        Raises:
            Exception: Se houver erro na criação
        """
        pass
    
    @abstractmethod
    async def obter_por_id(self, id: UUID) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu ID.
        
        Args:
            id: O ID único do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None se não existir
        """
        pass
    
    @abstractmethod
    async def obter_por_email(self, email: str) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu email.
        
        Args:
            email: O email do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None se não existir
        """
        pass
    
    @abstractmethod
    async def obter_todos(self, skip: int = 0, limit: int = 100) -> List[Usuario]:
        """
        Obtém todos os usuários com paginação.
        
        Args:
            skip: Número de registros a pular
            limit: Número máximo de registros a retornar
            
        Returns:
            List[Usuario]: Lista de usuários
        """
        pass
    
    @abstractmethod
    async def atualizar(self, usuario: Usuario) -> Usuario:
        """
        Atualiza um usuário existente.
        
        Args:
            usuario: A entidade Usuario com os dados atualizados
            
        Returns:
            Usuario: O usuário atualizado
            
        Raises:
            Exception: Se o usuário não existir ou houver erro na atualização
        """
        pass
    
    @abstractmethod
    async def deletar(self, id: UUID) -> bool:
        """
        Deleta um usuário pelo seu ID.
        
        Args:
            id: O ID único do usuário a ser deletado
            
        Returns:
            bool: True se o usuário foi deletado, False se não existia
        """
        pass
    
    @abstractmethod
    async def existe_email(self, email: str, excluir_id: Optional[UUID] = None) -> bool:
        """
        Verifica se já existe um usuário com o email informado.
        
        Args:
            email: O email a ser verificado
            excluir_id: ID a ser excluído da verificação (útil para atualizações)
            
        Returns:
            bool: True se o email já existe, False caso contrário
        """
        pass