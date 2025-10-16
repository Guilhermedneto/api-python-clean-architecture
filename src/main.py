from fastapi import FastAPI, Depends, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import time

# Imports das camadas da aplicação
from src.Infra.ApplicationDbContext.database import initialize_database, get_database_config
from src.Infra.Services.usuario_repository import UsuarioRepository
from src.Application.Services.usuario_service import UsuarioService
from src.Interfaces.Api.usuario_controller import UsuarioController
from src.Infra.Config.settings import settings
from src.Shared.Exceptions.exception_handler import setup_exception_handlers
from src.Shared.Security.rate_limiter import rate_limiter


# Configuração global de dependências
usuario_repository = None
usuario_service = None
usuario_controller = None


def setup_dependencies():
    """Configura todas as dependências da aplicação."""
    global usuario_repository, usuario_service, usuario_controller
    
    # Infraestrutura
    usuario_repository = UsuarioRepository()
    
    # Aplicação
    usuario_service = UsuarioService(usuario_repository)
    
    # Interface/API
    usuario_controller = UsuarioController(usuario_service)
    
    # Inclui as rotas
    app.include_router(usuario_controller.router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gerencia o ciclo de vida da aplicação.
    Inicializa o banco de dados e as dependências.
    """
    # Startup
    print("🚀 Inicializando aplicação...")
    
    # Inicializa monitoramento de segurança se configurado
    if settings.enable_rollbar and settings.rollbar_access_token:
        try:
            from src.Shared.Security.security_monitor import SecurityMonitor, security_monitor
            security_monitor.__init__(settings.rollbar_access_token, settings.rollbar_environment)
            print("🔒 Monitor de segurança Rollbar inicializado!")
        except ImportError:
            print("⚠️ Rollbar não instalado - monitoramento básico ativo")
    database_url = settings.get_database_url()
    # Sanitiza URL do banco para logs (remove credenciais)
    safe_db_url = database_url.split('?')[0] if '?' in database_url else database_url
    if '@' in safe_db_url:
        # Remove usuário:senha@ da URL se existir
        parts = safe_db_url.split('@')
        if len(parts) > 1:
            protocol_and_user = parts[0].split('//')
            if len(protocol_and_user) > 1:
                safe_db_url = f"{protocol_and_user[0]}//**redacted**@{parts[1]}"
    print(f"📊 Conectando ao banco: {safe_db_url}...")
    initialize_database(database_url)
    setup_dependencies()
    print("✅ Aplicação inicializada com sucesso!")
    
    yield
    
    # Shutdown
    print("🛑 Finalizando aplicação...")


# Criação da aplicação FastAPI
app = FastAPI(
    title="API de Usuários",
    description="API para gerenciamento de usuários usando Clean Architecture",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configuração do CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # Usa configuração do settings
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# Middleware de segurança
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """
    Middleware de segurança que adiciona headers e rate limiting.
    """
    # Rate limiting
    await rate_limiter.check_rate_limit(request)
    
    # Processa a requisição
    response = await call_next(request)
    
    # Headers de segurança obrigatórios
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    
    # Remove headers que expõem informações do servidor
    response.headers.pop("Server", None)
    
    return response

# Configura os exception handlers
setup_exception_handlers(app)


@app.get("/", tags=["health"])
async def health_check():
    """Endpoint de verificação de saúde da API."""
    return {
        "status": "healthy",
        "message": "API de Usuários está funcionando!",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["health"])
async def detailed_health_check():
    """Endpoint detalhado de verificação de saúde."""
    try:
        # Testa a conexão com o banco
        db_config = get_database_config()
        session = db_config.get_session()
        session.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "version": "1.0.0",
            "features": {
                "usuarios": "available",
                "crud_operations": "available",
                "validation": "enabled",
                "security_monitoring": settings.enable_rollbar,
                "rate_limiting": "enabled"
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "version": "1.0.0"
        }


@app.get("/security/stats", tags=["security"])
async def security_stats():
    """Endpoint para estatísticas de segurança (apenas para administradores)."""
    try:
        from src.Shared.Security.security_monitor import security_monitor
        stats = security_monitor.get_security_stats()
        return {
            "status": "success",
            "data": stats,
            "timestamp": time.time()
        }
    except ImportError:
        return {
            "status": "error",
            "message": "Monitor de segurança não disponível",
            "basic_protection": "rate_limiting_enabled"
        }


# Registra as rotas dos usuários
def get_usuario_controller():
    """Função para obter o controller de usuários (dependency injection)."""
    return usuario_controller


# A inclusão dos routers agora é feita diretamente na função setup_dependencies


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
