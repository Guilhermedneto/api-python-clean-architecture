@echo off
echo 🚀 Ativando ambiente virtual Python...
call venv\Scripts\activate.bat
echo ✅ Ambiente virtual ativo! Você pode usar:
echo    python -m src.main          (para executar a API)
echo    python test_sql_server.py   (para testar SQL Server)
echo    pip install -r requirements.txt (para instalar dependências)
echo.
echo 💡 Para desativar: deactivate
cmd /k