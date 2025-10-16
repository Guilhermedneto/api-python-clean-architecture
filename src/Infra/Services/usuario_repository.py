from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from ...Domain.Entities.usuario import Usuario
from ...Domain.Repositories.iusuario_repository import IUsuarioRepository
from ...Domain.Exceptions.usuario_exceptions import EmailJaExisteException, UsuarioNotFoundException
from ...Shared.Exceptions.infrastructure_exceptions import DatabaseException, ConnectionException, RepositoryException
from ..ApplicationDbContext.database import UsuarioModel, get_database_config
from ..Mappers.usuario_mapper import UsuarioMapper


class UsuarioRepository(IUsuarioRepository):
    """
    Implementação concreta do repositório de usuários usando SQLAlchemy.
    
    Esta classe implementa a interface IUsuarioRepository,
    fornecendo persistência real para a entidade Usuario.
    """
    
    def __init__(self):
        """Inicializa o repositório."""
        self._db_config = get_database_config()
    
    def _get_session(self) -> Session:
        """Obtém uma nova sessão do banco de dados."""
        return self._db_config.get_session()
    
    async def criar(self, usuario: Usuario) -> Usuario:
        """
        Cria um novo usuário no banco de dados.
        
        Args:
            usuario: A entidade Usuario a ser criada
            
        Returns:
            Usuario: O usuário criado
            
        Raises:
            EmailJaExisteException: Se o email já existir
            RepositoryException: Se houver erro na criação
        """
        session = None
        try:
            session = self._get_session()
            
            # Verifica se o email já existe
            existing = session.query(UsuarioModel).filter(
                UsuarioModel.email == usuario.email.value
            ).first()
            
            if existing:
                raise EmailJaExisteException(usuario.email.value, existing.id)
            
            # Converte entidade para modelo e salva
            model = UsuarioMapper.to_model(usuario)
            session.add(model)
            session.commit()
            session.refresh(model)
            
            # Converte de volta para entidade
            return UsuarioMapper.to_entity(model)
            
        except EmailJaExisteException:
            if session:
                session.rollback()
            raise
        except IntegrityError as e:
            if session:
                session.rollback()
            raise EmailJaExisteException(usuario.email.value) from e
        except SQLAlchemyError as e:
            if session:
                session.rollback()
            raise RepositoryException("UsuarioRepository", "criar", str(usuario.id), e) from e
        except Exception as e:
            if session:
                session.rollback()
            raise RepositoryException("UsuarioRepository", "criar", str(usuario.id), e) from e
        finally:
            if session:
                session.close()
    
    async def obter_por_id(self, id: UUID) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu ID.
        
        Args:
            id: O ID único do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None se não existir
            
        Raises:
            RepositoryException: Se houver erro na consulta
        """
        session = None
        try:
            session = self._get_session()
            model = session.query(UsuarioModel).filter(UsuarioModel.id == id).first()
            if model:
                return UsuarioMapper.to_entity(model)
            return None
        except SQLAlchemyError as e:
            raise RepositoryException("UsuarioRepository", "obter_por_id", str(id), e) from e
        except Exception as e:
            raise RepositoryException("UsuarioRepository", "obter_por_id", str(id), e) from e
        finally:
            if session:
                session.close()
    
    async def obter_por_email(self, email: str) -> Optional[Usuario]:
        """
        Obtém um usuário pelo seu email.
        
        Args:
            email: O email do usuário
            
        Returns:
            Optional[Usuario]: O usuário encontrado ou None se não existir
        """
        session = self._get_session()
        try:
            model = session.query(UsuarioModel).filter(
                UsuarioModel.email == email.lower()
            ).first()
            if model:
                return UsuarioMapper.to_entity(model)
            return None
        finally:
            session.close()
    
    async def obter_todos(self, skip: int = 0, limit: int = 100) -> List[Usuario]:
        """
        Obtém todos os usuários com paginação.
        
        Args:
            skip: Número de registros a pular
            limit: Número máximo de registros a retornar
            
        Returns:
            List[Usuario]: Lista de usuários
        """
        session = self._get_session()
        try:
            models = session.query(UsuarioModel).order_by(UsuarioModel.nome).offset(skip).limit(limit).all()
            return [UsuarioMapper.to_entity(model) for model in models]
        finally:
            session.close()
    
    async def atualizar(self, usuario: Usuario) -> Usuario:
        """
        Atualiza um usuário existente.
        
        Args:
            usuario: A entidade Usuario com os dados atualizados
            
        Returns:
            Usuario: O usuário atualizado
            
        Raises:
            ValueError: Se o usuário não existir ou se o email já estiver em uso
            Exception: Se houver erro na atualização
        """
        session = self._get_session()
        try:
            # Busca o usuário existente
            existing_model = session.query(UsuarioModel).filter(
                UsuarioModel.id == usuario.id
            ).first()
            
            if not existing_model:
                raise ValueError(f"Usuário com ID {usuario.id} não encontrado")
            
            # Verifica se o email já existe em outro usuário
            email_conflict = session.query(UsuarioModel).filter(
                UsuarioModel.email == usuario.email.value,
                UsuarioModel.id != usuario.id
            ).first()
            
            if email_conflict:
                raise ValueError(f"Já existe outro usuário com o email {usuario.email.value}")
            
            # Atualiza o modelo
            UsuarioMapper.update_model_from_entity(existing_model, usuario)
            session.commit()
            session.refresh(existing_model)
            
            return UsuarioMapper.to_entity(existing_model)
            
        except IntegrityError as e:
            session.rollback()
            raise ValueError("Erro de integridade: Email já existe") from e
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    async def deletar(self, id: UUID) -> bool:
        """
        Deleta um usuário pelo seu ID.
        
        Args:
            id: O ID único do usuário a ser deletado
            
        Returns:
            bool: True se o usuário foi deletado, False se não existia
        """
        session = self._get_session()
        try:
            model = session.query(UsuarioModel).filter(UsuarioModel.id == id).first()
            if model:
                session.delete(model)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    async def existe_email(self, email: str, excluir_id: Optional[UUID] = None) -> bool:
        """
        Verifica se já existe um usuário com o email informado.
        
        Args:
            email: O email a ser verificado
            excluir_id: ID a ser excluído da verificação (útil para atualizações)
            
        Returns:
            bool: True se o email já existe, False caso contrário
        """
        session = self._get_session()
        try:
            query = session.query(UsuarioModel).filter(
                UsuarioModel.email == email.lower()
            )
            
            if excluir_id:
                query = query.filter(UsuarioModel.id != excluir_id)
            
            return query.first() is not None
        finally:
            session.close()