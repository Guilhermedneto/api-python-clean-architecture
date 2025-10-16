"""
Limitador de taxa de requisições para proteger contra ataques de força bruta e DDoS.
"""
import time
from collections import defaultdict, deque
from typing import Dict, Deque
from fastapi import HTTPException, Request
import asyncio


class RateLimiter:
    """
    Implementa rate limiting baseado em IP com janela deslizante.
    """
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        """
        Inicializa o rate limiter.
        
        Args:
            max_requests: Número máximo de requisições por janela
            window_seconds: Tamanho da janela em segundos
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()
    
    async def is_allowed(self, client_ip: str) -> bool:
        """
        Verifica se a requisição é permitida para o IP.
        
        Args:
            client_ip: IP do cliente
            
        Returns:
            bool: True se permitido, False caso contrário
        """
        async with self._lock:
            now = time.time()
            
            # Remove requisições antigas da janela
            while (self.requests[client_ip] and 
                   now - self.requests[client_ip][0] > self.window_seconds):
                self.requests[client_ip].popleft()
            
            # Verifica se excedeu o limite
            if len(self.requests[client_ip]) >= self.max_requests:
                return False
            
            # Adiciona a requisição atual
            self.requests[client_ip].append(now)
            return True
    
    async def check_rate_limit(self, request: Request):
        """
        Middleware para verificar rate limit.
        
        Args:
            request: Requisição FastAPI
            
        Raises:
            HTTPException: Se exceder o rate limit
        """
        # Obtém o IP real do cliente (considera proxies)
        client_ip = self._get_client_ip(request)
        
        if not await self.is_allowed(client_ip):
            # Log evento de rate limiting para monitoramento
            try:
                from .security_monitor import security_monitor
                await security_monitor.log_rate_limit_exceeded(request, client_ip)
            except ImportError:
                # Fallback se monitor não disponível
                pass
            
            raise HTTPException(
                status_code=429,
                detail={
                    "error": True,
                    "error_code": "RATE_LIMIT_EXCEEDED",
                    "message": "Muitas requisições. Tente novamente em alguns instantes.",
                    "retry_after": self.window_seconds
                }
            )
    
    def _get_client_ip(self, request: Request) -> str:
        """
        Obtém o IP real do cliente considerando proxies.
        
        Args:
            request: Requisição FastAPI
            
        Returns:
            str: IP do cliente
        """
        # Verifica headers de proxy primeiro
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Pega o primeiro IP da lista (cliente original)
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        
        # Fallback para IP direto
        return request.client.host if request.client else "unknown"


# Instância global do rate limiter
rate_limiter = RateLimiter(max_requests=100, window_seconds=60)

# Rate limiter mais restritivo para endpoints sensíveis
auth_rate_limiter = RateLimiter(max_requests=10, window_seconds=60)