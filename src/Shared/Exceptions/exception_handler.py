from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
from typing import Dict, Any

from ...Domain.Exceptions import (
    DomainException,
    UsuarioNotFoundException,
    EmailJaExisteException,
    ValidationException
)
from ..Exceptions.application_exceptions import (
    ApplicationException,
    CommandValidationException,
    QueryValidationException,
    ServiceUnavailableException,
    ConcurrencyException
)
from ..Exceptions.infrastructure_exceptions import (
    InfrastructureException,
    DatabaseException,
    ConnectionException,
    RepositoryException
)

# Logger para exceções
logger = logging.getLogger(__name__)


class ExceptionHandler:
    """
    Centralizador de tratamento de exceções para FastAPI.
    
    Converte exceções de domínio, aplicação e infraestrutura
    em respostas HTTP apropriadas.
    """
    
    @staticmethod
    def create_error_response(
        status_code: int, 
        error_code: str, 
        message: str, 
        details: Dict[str, Any] = None,
        request_id: str = None
    ) -> JSONResponse:
        """
        Cria uma resposta de erro padronizada.
        
        Args:
            status_code: Código HTTP
            error_code: Código de erro interno
            message: Mensagem de erro
            details: Detalhes adicionais
            request_id: ID da requisição para rastreamento
            
        Returns:
            JSONResponse com erro formatado
        """
        error_data = {
            "error": True,
            "error_code": error_code,
            "message": message,
            "status_code": status_code
        }
        
        if details:
            error_data["details"] = details
            
        if request_id:
            error_data["request_id"] = request_id
        
        return JSONResponse(
            status_code=status_code,
            content=error_data
        )


def setup_exception_handlers(app):
    """
    Configura todos os handlers de exceção para a aplicação FastAPI.
    
    Args:
        app: Instância do FastAPI
    """
    
    @app.exception_handler(UsuarioNotFoundException)
    async def usuario_not_found_handler(request: Request, exc: UsuarioNotFoundException):
        """Trata exceções de usuário não encontrado."""
        logger.warning(f"Usuário não encontrado: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details
        )
    
    @app.exception_handler(EmailJaExisteException)
    async def email_already_exists_handler(request: Request, exc: EmailJaExisteException):
        """Trata exceções de email duplicado."""
        logger.warning(f"Email já existe: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_409_CONFLICT,
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details
        )
    
    @app.exception_handler(ValidationException)
    async def domain_validation_handler(request: Request, exc: ValidationException):
        """Trata exceções de validação de domínio."""
        logger.warning(f"Erro de validação: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details
        )
    
    @app.exception_handler(DomainException)
    async def domain_exception_handler(request: Request, exc: DomainException):
        """Trata exceções gerais de domínio."""
        logger.error(f"Erro de domínio: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details
        )
    
    @app.exception_handler(CommandValidationException)
    async def command_validation_handler(request: Request, exc: CommandValidationException):
        """Trata exceções de validação de comando."""
        logger.warning(f"Erro de validação de comando: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details
        )
    
    @app.exception_handler(ServiceUnavailableException)
    async def service_unavailable_handler(request: Request, exc: ServiceUnavailableException):
        """Trata exceções de serviço indisponível."""
        logger.error(f"Serviço indisponível: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code=exc.error_code,
            message="Serviço temporariamente indisponível. Tente novamente em alguns instantes.",
            details=exc.details
        )
    
    @app.exception_handler(ConcurrencyException)
    async def concurrency_handler(request: Request, exc: ConcurrencyException):
        """Trata exceções de concorrência."""
        logger.warning(f"Conflito de concorrência: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_409_CONFLICT,
            error_code=exc.error_code,
            message="Conflito detectado. O recurso foi modificado por outro usuário. Tente novamente.",
            details=exc.details
        )
    
    @app.exception_handler(ApplicationException)
    async def application_exception_handler(request: Request, exc: ApplicationException):
        """Trata exceções gerais de aplicação."""
        logger.error(f"Erro de aplicação: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=exc.error_code,
            message="Erro interno da aplicação. Entre em contato com o suporte se o problema persistir.",
            details=exc.details
        )
    
    @app.exception_handler(ConnectionException)
    async def connection_exception_handler(request: Request, exc: ConnectionException):
        """Trata exceções de conexão com banco."""
        logger.error(f"Erro de conexão: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code=exc.error_code,
            message="Serviço temporariamente indisponível. Tente novamente em alguns instantes.",
            details={"type": "database_connection_error"}
        )
    
    @app.exception_handler(DatabaseException)
    async def database_exception_handler(request: Request, exc: DatabaseException):
        """Trata exceções de banco de dados."""
        logger.error(f"Erro de banco: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=exc.error_code,
            message="Erro interno do servidor. Tente novamente ou contate o suporte.",
            details={"type": "database_error"}
        )
    
    @app.exception_handler(InfrastructureException)
    async def infrastructure_exception_handler(request: Request, exc: InfrastructureException):
        """Trata exceções gerais de infraestrutura."""
        logger.error(f"Erro de infraestrutura: {exc.message}", extra={"details": exc.details})
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=exc.error_code,
            message="Erro interno do servidor. Tente novamente ou contate o suporte.",
            details={"type": "infrastructure_error"}
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Trata erros de validação do Pydantic/FastAPI."""
        logger.warning(f"Erro de validação de request: {str(exc)}")
        
        # Formata os erros do Pydantic de forma mais legível em português
        errors = {}
        
        def translate_field_name(field_path: str) -> str:
            """Traduz nomes de campos para português."""
            field_translations = {
                "nome": "nome",
                "email": "e-mail", 
                "idade": "idade",
                "body": "dados"
            }
            
            parts = field_path.split(" -> ")
            translated_parts = []
            for part in parts:
                translated_parts.append(field_translations.get(part, part))
            
            return " → ".join(translated_parts)
        
        def translate_error_message(msg: str, field: str = "") -> str:
            """Traduz mensagens de erro para português."""
            msg_lower = msg.lower()
            
            # Mensagens específicas para email
            if "email" in msg_lower:
                if "@-sign" in msg_lower or "must have an @" in msg_lower:
                    return "deve conter o símbolo @ para ser um e-mail válido"
                elif "not a valid email" in msg_lower:
                    return "formato de e-mail inválido"
                elif "email address" in msg_lower:
                    return "deve ser um endereço de e-mail válido"
            
            # Mensagens gerais
            if "field required" in msg_lower:
                return "campo obrigatório"
            elif "ensure this value is greater than or equal to" in msg_lower:
                import re
                match = re.search(r'(\d+)', msg)
                valor = match.group(1) if match else "0"
                return f"deve ser maior ou igual a {valor}"
            elif "ensure this value is less than or equal to" in msg_lower:
                import re
                match = re.search(r'(\d+)', msg)
                valor = match.group(1) if match else "1000"
                return f"deve ser menor ou igual a {valor}"
            elif "string too short" in msg_lower:
                return "texto muito curto"
            elif "string too long" in msg_lower:
                return "texto muito longo"
            elif "not a valid integer" in msg_lower:
                return "deve ser um número inteiro válido"
            elif "value is not a valid" in msg_lower:
                return "valor inválido"
            else:
                return msg
        
        for error in exc.errors():
            field_path = " -> ".join(str(loc) for loc in error["loc"])
            field_name = translate_field_name(field_path)
            translated_msg = translate_error_message(error["msg"], field_name)
            
            errors[field_name] = translated_msg
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            message="Dados inválidos fornecidos. Verifique os campos e tente novamente.",
            details={
                "field_errors": errors,
                "dica": "Corrija os campos indicados e envie novamente"
            }
        )
    
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        """Trata exceções HTTP gerais."""
        logger.warning(f"HTTP Exception: {exc.status_code} - {exc.detail}")
        
        return ExceptionHandler.create_error_response(
            status_code=exc.status_code,
            error_code="HTTP_ERROR",
            message=str(exc.detail)
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Trata todas as outras exceções não capturadas."""
        logger.error(f"Erro não tratado: {str(exc)}", exc_info=True)
        
        return ExceptionHandler.create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_SERVER_ERROR",
            message="Ocorreu um erro interno no servidor. Nossa equipe foi notificada e está trabalhando na correção. Tente novamente em alguns instantes.",
            details={
                "type": "unexpected_error",
                "dica": "Se o problema persistir, entre em contato com o suporte técnico"
            }
        )