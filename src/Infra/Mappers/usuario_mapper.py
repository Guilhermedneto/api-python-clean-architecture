from typing import Optional
from uuid import UUID
from ...Domain.Entities.usuario import Usuario
from ...Domain.Value_objects.email import Email
from ...Domain.Value_objects.idade import Idade
from ..ApplicationDbContext.database import UsuarioModel


class UsuarioMapper:
    """
    Mapper responsável por converter entre a entidade Usuario e o modelo UsuarioModel.
    
    Esta classe implementa o padrão Mapper, fazendo a tradução entre
    a representação de domínio (Usuario) e a representação de persistência (UsuarioModel).
    """
    
    @staticmethod
    def to_model(usuario: Usuario) -> UsuarioModel:
        """
        Converte uma entidade Usuario para UsuarioModel (SQLAlchemy).
        
        Args:
            usuario: A entidade de domínio Usuario
            
        Returns:
            UsuarioModel: O modelo para persistência
        """
        return UsuarioModel(
            id=usuario.id,
            nome=usuario.nome,
            email=usuario.email.value,
            idade=usuario.idade.value
        )
    
    @staticmethod
    def to_entity(model: UsuarioModel) -> Usuario:
        """
        Converte um UsuarioModel (SQLAlchemy) para entidade Usuario.
        
        Args:
            model: O modelo de persistência
            
        Returns:
            Usuario: A entidade de domínio
        """
        return Usuario(
            id=model.id,
            nome=model.nome,
            email=Email(model.email),
            idade=Idade(model.idade)
        )
    
    @staticmethod
    def update_model_from_entity(model: UsuarioModel, usuario: Usuario) -> UsuarioModel:
        """
        Atualiza um modelo existente com dados da entidade.
        
        Args:
            model: O modelo existente a ser atualizado
            usuario: A entidade com os novos dados
            
        Returns:
            UsuarioModel: O modelo atualizado
        """
        model.nome = usuario.nome
        model.email = usuario.email.value
        model.idade = usuario.idade.value
        return model