# Script para ativar o ambiente virtual no PowerShell
Write-Host "🚀 Ativando ambiente virtual Python..." -ForegroundColor Green

# Verifica se o ambiente virtual existe
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Ambiente virtual não encontrado!" -ForegroundColor Red
    Write-Host "Execute: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Ativa o ambiente virtual
& .\venv\Scripts\Activate.ps1

Write-Host "✅ Ambiente virtual ativo!" -ForegroundColor Green
Write-Host "💡 Comandos úteis:" -ForegroundColor Cyan
Write-Host "   python -m src.main          (executar a API)" -ForegroundColor White
Write-Host "   python test_sql_server.py   (testar SQL Server)" -ForegroundColor White
Write-Host "   pip install -r requirements.txt (instalar dependências)" -ForegroundColor White
Write-Host ""
Write-Host "🛑 Para desativar: deactivate" -ForegroundColor Yellow