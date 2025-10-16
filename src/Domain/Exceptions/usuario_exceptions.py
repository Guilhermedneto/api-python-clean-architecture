from uuid import UUID
from typing import Optional, Dict, Any
from .base_exception import DomainEntityNotFoundException, DomainEntityAlreadyExistsException, ValidationException


class UsuarioNotFoundException(DomainEntityNotFoundException):
    """
    Exceção lançada quando um usuário não é encontrado.
    """
    
    def __init__(self, identifier: str, identifier_type: str = "ID"):
        """
        Inicializa a exceção de usuário não encontrado.
        
        Args:
            identifier: O identificador que foi buscado (ID, email, etc.)
            identifier_type: Tipo do identificador (ID, email, etc.)
        """
        # Traduz o tipo de identificador para português
        tipo_traduzido = {
            "ID": "ID",
            "id": "ID", 
            "email": "e-mail",
            "Email": "e-mail",
            "nome": "nome",
            "Name": "nome"
        }.get(identifier_type, identifier_type)
        
        message = f"Usuário não encontrado com {tipo_traduzido}: {identifier}"
        details = {
            "identifier": identifier,
            "identifier_type": identifier_type,
            "message_pt": message
        }
        super().__init__(
            message=message,
            error_code="USUARIO_NAO_ENCONTRADO", 
            details=details
        )


class EmailJaExisteException(DomainEntityAlreadyExistsException):
    """
    Exceção lançada quando tentamos criar um usuário com email que já existe.
    """
    
    def __init__(self, email: str, existing_user_id: Optional[UUID] = None):
        """
        Inicializa a exceção de email duplicado.
        
        Args:
            email: O email que já existe
            existing_user_id: ID do usuário que já possui este email
        """
        message = f"Já existe um usuário cadastrado com o e-mail: {email}"
        details = {
            "email": email,
            "existing_user_id": str(existing_user_id) if existing_user_id else None,
            "message_pt": message,
            "sugestao": "Verifique se o e-mail está correto ou tente fazer login com este e-mail"
        }
        super().__init__(
            message=message,
            error_code="EMAIL_JA_EXISTE",
            details=details
        )


class IdadeInvalidaException(ValidationException):
    """
    Exceção lançada quando a idade é inválida.
    """
    
    def __init__(self, idade: int, motivo: str = ""):
        """
        Inicializa a exceção de idade inválida.
        
        Args:
            idade: A idade inválida
            motivo: Motivo específico da invalidez
        """
        # Mensagens em português mais amigáveis
        if "inteiro" in motivo:
            message = f"Idade deve ser um número inteiro válido, mas foi informado: {idade}"
        elif "negativa" in motivo:
            message = f"Idade não pode ser negativa. Valor informado: {idade}"
        elif "150" in motivo:
            message = f"Idade não pode ser maior que 150 anos. Valor informado: {idade}"
        else:
            message = f"Idade inválida: {idade}"
            if motivo:
                message += f" - {motivo}"
        
        details = {
            "idade": idade,
            "motivo": motivo,
            "message_pt": message,
            "limite_minimo": 0,
            "limite_maximo": 150
        }
        super().__init__(
            message=message,
            error_code="IDADE_INVALIDA",
            details=details
        )


class EmailInvalidoException(ValidationException):
    """
    Exceção lançada quando o formato do email é inválido.
    """
    
    def __init__(self, email: str, motivo: str = "formato inválido"):
        """
        Inicializa a exceção de email inválido.
        
        Args:
            email: O email inválido
            motivo: Motivo específico da invalidez
        """
        # Mensagens em português mais específicas
        if "vazio" in motivo:
            message = "O campo e-mail é obrigatório e não pode estar vazio"
        elif "string" in motivo:
            message = f"E-mail deve ser um texto válido, mas foi informado: {type(email).__name__}"
        elif "formato" in motivo:
            message = f"Formato de e-mail inválido: {email}. Use o formato: exemplo@dominio.com"
        else:
            message = f"E-mail inválido: {email} - {motivo}"
        
        details = {
            "email": email,
            "motivo": motivo,
            "message_pt": message,
            "exemplo_valido": "usuario@exemplo.com",
            "dica": "Verifique se o e-mail contém @ e um domínio válido"
        }
        super().__init__(
            message=message,
            error_code="EMAIL_INVALIDO",
            details=details
        )


class NomeInvalidoException(ValidationException):
    """
    Exceção lançada quando o nome é inválido.
    """
    
    def __init__(self, nome: str, motivo: str = ""):
        """
        Inicializa a exceção de nome inválido.
        
        Args:
            nome: O nome inválido
            motivo: Motivo específico da invalidez
        """
        # Mensagens em português mais específicas
        if "vazio" in motivo:
            message = "O campo nome é obrigatório e não pode estar vazio"
        elif "200 caracteres" in motivo:
            message = f"Nome muito longo: {len(nome)} caracteres. O limite é de 200 caracteres"
        else:
            message = f"Nome inválido: '{nome}'"
            if motivo:
                message += f" - {motivo}"
        
        details = {
            "nome": nome,
            "motivo": motivo,
            "message_pt": message,
            "tamanho_atual": len(nome) if nome else 0,
            "tamanho_maximo": 200,
            "dica": "Informe um nome válido com até 200 caracteres"
        }
        super().__init__(
            message=message,
            error_code="NOME_INVALIDO",
            details=details
        )