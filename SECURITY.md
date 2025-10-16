# 🔒 Guia de Segurança - API de Usuários

## ⚠️ VULNERABILIDADES CORRIGIDAS

### 1. **CORS Permissivo** ✅ CORRIGIDO
- **Problema:** `allow_origins=["*"]` permitia qualquer domínio
- **Correção:** Lista específica de domínios permitidos
- **Impacto:** Previne ataques CSRF e data exfiltration

### 2. **Headers de Segurança** ✅ CORRIGIDO
- **Adicionado:**
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `X-XSS-Protection: 1; mode=block`
  - `Content-Security-Policy`
  - `Referrer-Policy: strict-origin-when-cross-origin`

### 3. **Rate Limiting** ✅ IMPLEMENTADO
- **Limite:** 100 requisições por minuto por IP
- **Proteção:** Ataques de força bruta e DDoS
- **Resposta:** HTTP 429 quando excedido

### 4. **Sanitização de Input** ✅ IMPLEMENTADO
- **SQL Injection:** Filtros para padrões maliciosos
- **XSS:** Escape de HTML e remoção de scripts
- **Validação:** Limites de tamanho e formato

### 5. **Exposição de Dados** ✅ CORRIGIDO
- **Logs:** URLs sanitizadas (credenciais removidas)
- **Headers:** Informações do servidor removidas
- **Erros:** Detalhes internos não expostos

## 🛡️ CONFIGURAÇÕES DE SEGURANÇA

### CORS Seguro
```python
CORS_ORIGINS=["https://meudominio.com"]  # Nunca use "*"
CORS_ALLOW_CREDENTIALS=true             # Apenas se necessário
```

### Rate Limiting
```python
RATE_LIMIT_REQUESTS=50    # Requisições por janela
RATE_LIMIT_WINDOW=60      # Janela em segundos
```

### Headers de Segurança Automáticos
- Aplicados a todas as respostas
- Configuração rigorosa por padrão
- Proteção contra XSS, Clickjacking, MIME-sniffing

## 🚨 RECOMENDAÇÕES ADICIONAIS

### 1. **HTTPS Obrigatório**
```bash
# Use sempre HTTPS em produção
uvicorn src.main:app --ssl-keyfile=key.pem --ssl-certfile=cert.pem
```

### 2. **Autenticação e Autorização**
- Implemente JWT ou OAuth2
- Use refresh tokens
- Validação de permissões por endpoint

### 3. **Logging de Segurança**
```python
# Log eventos de segurança
- Tentativas de rate limiting
- Falhas de autenticação
- Tentativas de SQL injection
- Acessos administrativos
```

### 4. **Validação de Entrada Rigorosa**
- Sempre sanitize inputs do usuário
- Use whitelist ao invés de blacklist
- Valide tipos, tamanhos e formatos

### 5. **Configuração de Banco Segura**
```python
# Use conexões criptografadas
DATABASE_URL=postgresql://user:pass@host/db?sslmode=require

# Princípio do menor privilégio
# Usuário da aplicação só com SELECT, INSERT, UPDATE, DELETE
```

### 6. **Monitoramento**
- Monitor rate limiting violations
- Track unusual access patterns
- Alert on security events

## ⚡ CONFIGURAÇÃO RÁPIDA SEGURA

### 1. **Instale dependências de segurança:**
```bash
pip install bleach cryptography
```

### 2. **Configure CORS restritivo:**
```env
CORS_ORIGINS=["https://seudominio.com"]
```

### 3. **Use HTTPS:**
```bash
# Gere certificados SSL
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes
```

### 4. **Configure rate limiting:**
```env
RATE_LIMIT_REQUESTS=50
RATE_LIMIT_WINDOW=60
```

## 🔍 TESTE DE SEGURANÇA

### 1. **Teste CORS:**
```bash
curl -H "Origin: https://site-malicioso.com" http://localhost:8000/usuarios
# Deve ser bloqueado
```

### 2. **Teste Rate Limiting:**
```bash
# Faça 101 requisições rápidas
for i in {1..101}; do curl http://localhost:8000/usuarios; done
# A partir da 101ª deve retornar HTTP 429
```

### 3. **Teste SQL Injection:**
```bash
curl -X POST http://localhost:8000/usuarios \
  -H "Content-Type: application/json" \
  -d '{"nome": "'; DROP TABLE usuarios; --", "email": "test@test.com", "idade": 25}'
# Deve ser sanitizado e rejeitado
```

### 4. **Teste XSS:**
```bash
curl -X POST http://localhost:8000/usuarios \
  -H "Content-Type: application/json" \
  -d '{"nome": "<script>alert('xss')</script>", "email": "test@test.com", "idade": 25}'
# Script deve ser removido
```

## 🎯 CHECKLIST DE SEGURANÇA

- ✅ CORS configurado corretamente
- ✅ Rate limiting implementado
- ✅ Headers de segurança adicionados
- ✅ Input sanitization ativo
- ✅ SQL injection protegido
- ✅ XSS prevention ativo
- ⚠️ HTTPS (configurar em produção)
- ⚠️ Autenticação (implementar se necessário)
- ⚠️ Logging de segurança (configurar)
- ⚠️ Backup seguro (implementar)

## � **ROLLBAR - MONITORAMENTO EM TEMPO REAL**

### **Configuração Rollbar:**

1. **Instale dependências:**
```bash
pip install rollbar structlog
```

2. **Configure no .env:**
```env
ENABLE_ROLLBAR=true
ROLLBAR_ACCESS_TOKEN=seu_token_rollbar_aqui
ROLLBAR_ENVIRONMENT=production
```

3. **Monitora automaticamente:**
- ✅ Ataques DDoS (>1000 req/min por IP)
- ✅ Rate limiting violations
- ✅ Tentativas SQL injection
- ✅ Tentativas XSS
- ✅ Requisições suspeitas
- ✅ Falhas de autenticação

### **Alertas Automáticos:**
- **Crítico:** Ataques DDoS detectados
- **Alto:** SQL Injection/XSS attempts
- **Warning:** Rate limiting excedido

### **Endpoint de Monitoramento:**
```http
GET /security/stats
```
Retorna estatísticas de segurança das últimas 24h.

## �🚧 PRÓXIMOS PASSOS

1. **Implementar autenticação JWT**
2. ✅ **Adicionar logging estruturado (Rollbar)**
3. ✅ **Configurar monitoramento de segurança**
4. **Implementar backup automatizado**
5. **Auditoria de segurança regular**

---

**⚠️ IMPORTANTE:** Esta API agora possui proteções básicas de segurança, mas sempre faça auditorias regulares e mantenha dependências atualizadas.