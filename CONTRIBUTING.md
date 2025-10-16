# 🤝 Guia de Contribuição

Obrigado por seu interesse em contribuir para a API de Usuários! Este documento fornece diretrizes para contribuições.

## 📋 Antes de Começar

### Pré-requisitos
- Python 3.11+
- Git configurado
- Conhecimento básico de Clean Architecture
- Leia nossa [documentação de segurança](./SECURITY.md)

### Configuração do Ambiente
```bash
# 1. Clone o repositório
git clone <url-do-repo>
cd "API - Python"

# 2. Crie ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
# source venv/bin/activate    # Linux/Mac

# 3. Instale dependências
pip install -r requirements.txt

# 4. Configure ambiente de desenvolvimento
cp .env.example .env

# 5. Execute testes
pytest src/Tests/ -v
```

## 🏗️ Estrutura do Projeto

```
src/
├── Domain/              # 🏛️ Regras de negócio puras
├── Application/         # 🎯 Casos de uso e orquestração
├── Infra/              # 🔧 Detalhes técnicos (DB, etc.)
├── Interfaces/         # 🌐 APIs e controllers
└── Shared/             # 🛠️ Utilitários compartilhados
```

## 🔄 Fluxo de Contribuição

### 1. **Issues**
- Verifique se a issue já existe
- Use templates apropriados
- Seja específico e detalhado
- Adicione labels relevantes

### 2. **Branches**
```bash
# Feature
git checkout -b feature/nome-da-feature

# Bugfix
git checkout -b bugfix/nome-do-bug

# Hotfix
git checkout -b hotfix/nome-do-hotfix
```

### 3. **Commits**
Use **Conventional Commits**:

```bash
feat: adiciona endpoint para busca de usuários por domínio
fix: corrige validação de email em value object
docs: atualiza documentação de segurança
style: formata código com black
refactor: extrai lógica de validação para service
test: adiciona testes para rate limiting
chore: atualiza dependências de segurança
security: adiciona sanitização contra XSS
```

### 4. **Pull Requests**
- Use template de PR
- Descreva mudanças claramente
- Referencie issues relacionadas
- Inclua testes
- Verifique se CI passou

## 🧪 Testes

### Executar Testes
```bash
# Todos os testes
pytest src/Tests/ -v

# Testes específicos
pytest src/Tests/Unit/ -v
pytest src/Tests/Integration/ -v

# Com coverage
pytest src/Tests/ --cov=src --cov-report=html
```

### Escrever Testes
- **Unit Tests**: Para lógica de domínio
- **Integration Tests**: Para fluxos completos
- **Security Tests**: Para validações de segurança

Exemplo:
```python
def test_criar_usuario_com_email_valido():
    # Arrange
    service = UsuarioService(mock_repository)
    command = CriarUsuarioCommand("João", "joao@email.com", 30)
    
    # Act
    usuario = await service.criar_usuario(command)
    
    # Assert
    assert usuario.nome == "João"
    assert usuario.email.value == "joao@email.com"
```

## 🔒 Segurança

### Requisitos de Segurança
- **Input Sanitization**: Todo input deve ser sanitizado
- **Rate Limiting**: Novos endpoints devem ter proteção
- **Validation**: Use value objects para validação
- **Exception Handling**: Não exponha dados internos

### Checklist de Segurança
- [ ] Input sanitizado
- [ ] Rate limiting aplicado
- [ ] Testes de segurança incluídos
- [ ] Não expõe dados sensíveis
- [ ] Usa HTTPS em produção

## 📝 Padrões de Código

### Python
```python
# Use type hints
def criar_usuario(nome: str, email: str, idade: int) -> Usuario:
    pass

# Use docstrings
def validar_email(email: str) -> bool:
    """
    Valida formato de email.
    
    Args:
        email: Email a ser validado
        
    Returns:
        bool: True se válido
    """
    pass
```

### Clean Architecture
- **Domain**: Apenas regras de negócio
- **Application**: Orquestração e casos de uso
- **Infrastructure**: Detalhes técnicos
- **Interface**: Adaptadores externos

### Nomenclatura
- **Classes**: PascalCase (`UsuarioService`)
- **Funções**: snake_case (`criar_usuario`)
- **Constantes**: UPPER_CASE (`MAX_PAGE_SIZE`)
- **Arquivos**: snake_case (`usuario_service.py`)

## 🏷️ Labels e Issues

### Labels de Issue
- `bug` - Problemas e erros
- `feature` - Novas funcionalidades
- `security` - Questões de segurança
- `documentation` - Melhorias na documentação
- `enhancement` - Melhorias existentes
- `question` - Dúvidas gerais

### Labels de Prioridade
- `critical` - Crítico (segurança, produção)
- `high` - Alta prioridade
- `medium` - Prioridade média
- `low` - Baixa prioridade

## 🎯 Áreas de Contribuição

### 🔧 **Backend/API**
- Novos endpoints
- Otimizações de performance
- Melhorias de segurança
- Suporte a novos bancos

### 🧪 **Testes**
- Cobertura de testes
- Testes de integração
- Testes de segurança
- Testes de performance

### 📚 **Documentação**
- README melhorias
- Documentação de API
- Guias de deployment
- Exemplos de uso

### 🔒 **Segurança**
- Auditoria de código
- Implementação de novos controles
- Monitoramento e alertas
- Análise de vulnerabilidades

## ❌ O que NÃO fazer

- ❌ Commitar arquivos `.env`
- ❌ Ignorar testes existentes
- ❌ Quebrar compatibilidade sem discussão
- ❌ Adicionar dependências desnecessárias
- ❌ Ignorar padrões de segurança
- ❌ Commits sem mensagem clara

## 📞 Contato

- **Issues**: Use GitHub Issues
- **Discussões**: GitHub Discussions
- **Segurança**: Veja [SECURITY.md](./SECURITY.md)

## 🏆 Reconhecimento

Contribuidores são reconhecidos no README e releases notes.

---

**Obrigado por contribuir! 🚀**