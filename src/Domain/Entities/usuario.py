from uuid import UUID, uuid4
from typing import Optional, Union
from dataclasses import dataclass
from ..Value_objects.email import Email
from ..Value_objects.idade import Idade
from ..Exceptions.usuario_exceptions import NomeInvalidoException


@dataclass
class Usuario:
    """
    Entidade Usuario representando um usuário do sistema.
    
    Attributes:
        id: Identificador único do usuário (GUID)
        nome: Nome completo do usuário
        email: Endereço de email do usuário (Value Object)
        idade: Idade do usuário em anos (Value Object)
    """
    id: UUID
    nome: str
    email: Email
    idade: Idade
    
    def __init__(self, nome: str, email: Union[str, Email], idade: Union[int, Idade], id: Optional[UUID] = None):
        """
        Inicializa uma nova instância da entidade Usuario.
        
        Args:
            nome: Nome completo do usuário
            email: Endereço de email do usuário (string ou Email)
            idade: Idade do usuário em anos (int ou Idade)
            id: ID do usuário (se não fornecido, será gerado automaticamente)
        """
        if not nome or not nome.strip():
            raise NomeInvalidoException(nome, "nome não pode ser vazio")
        
        if len(nome.strip()) > 200:
            raise NomeInvalidoException(nome, "nome não pode ter mais que 200 caracteres")
        
        self.id = id or uuid4()
        self.nome = nome.strip()
        
        # Garante que email seja um Value Object Email
        self.email = email if isinstance(email, Email) else Email(email)
        
        # Garante que idade seja um Value Object Idade
        self.idade = idade if isinstance(idade, Idade) else Idade(idade)
    
    def atualizar_dados(self, nome: str = None, email: Union[str, Email] = None, idade: Union[int, Idade] = None) -> None:
        """
        Atualiza os dados do usuário.
        
        Args:
            nome: Novo nome (opcional)
            email: Novo email (opcional)
            idade: Nova idade (opcional)
        """
        if nome is not None:
            if not nome or not nome.strip():
                raise NomeInvalidoException(nome, "nome não pode ser vazio")
            if len(nome.strip()) > 200:
                raise NomeInvalidoException(nome, "nome não pode ter mais que 200 caracteres")
            self.nome = nome.strip()
        
        if email is not None:
            self.email = email if isinstance(email, Email) else Email(email)
        
        if idade is not None:
            self.idade = idade if isinstance(idade, Idade) else Idade(idade)
    
    def is_adulto(self) -> bool:
        """Verifica se o usuário é adulto."""
        return self.idade.is_adulto()
    
    def is_idoso(self) -> bool:
        """Verifica se o usuário é idoso."""
        return self.idade.is_idoso()
    
    def get_email_domain(self) -> str:
        """Retorna o domínio do email do usuário."""
        return self.email.get_domain()
    
    def __str__(self) -> str:
        return f"Usuario(id={self.id}, nome='{self.nome}', email='{self.email}', idade={self.idade})"
    
    def __repr__(self) -> str:
        return self.__str__()