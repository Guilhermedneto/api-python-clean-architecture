"""
Script para testar a conexão com SQL Server e criar o banco se necessário.
"""

import sys
import os

# Adiciona o diretório atual ao path para importar src
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from src.Shared.Utils.sql_server_helper import SqlServerConnectionHelper
    from src.Infra.ApplicationDbContext.database import DatabaseConfig
except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    print("💡 Verifique se está executando do diretório raiz do projeto")
    sys.exit(1)


def test_sql_server_connection():
    """Testa a conexão com SQL Server."""
    
    # Sua string de conexão
    connection_string = "Data Source=HOME\\SQLEXPRESS;Integrated Security=True;Persist Security Info=False;Pooling=False;MultipleActiveResultSets=False;Encrypt=True;TrustServerCertificate=True;Application Name=\"API Usuarios\";Command Timeout=30"
    
    print("🔧 Testando conexão com SQL Server...")
    print(f"📡 Servidor: HOME\\SQLEXPRESS")
    
    try:
        # Converte para URL SQLAlchemy
        helper = SqlServerConnectionHelper()
        
        # Primeiro testa conexão com master
        master_url = helper.get_master_db_url(connection_string)
        print(f"🔗 Testando conexão com master...")
        
        from sqlalchemy import create_engine, text
        master_engine = create_engine(master_url)
        
        # Testa conexão com master
        with master_engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            test_value = result.fetchone()[0]
            
            if test_value == 1:
                print("✅ Conexão com SQL Server bem-sucedida!")
                
                # Verifica se o banco UsuariosDB existe
                print("🔍 Verificando se banco UsuariosDB existe...")
                result = conn.execute(
                    text("SELECT database_id FROM sys.databases WHERE name = :db_name"),
                    {"db_name": "UsuariosDB"}
                )
                
                if result.fetchone() is None:
                    print("🏗️ Criando banco UsuariosDB...")
        
        # CREATE DATABASE precisa ser executado fora de transação
        # Vamos usar uma conexão específica para isso
        master_engine_autocommit = create_engine(master_url.replace('?', '?autocommit=true&') if '?' in master_url else master_url + '?autocommit=true')
        
        # Verifica novamente se precisa criar o banco (fora da transação anterior)
        with master_engine.connect() as conn:
            result = conn.execute(
                text("SELECT database_id FROM sys.databases WHERE name = :db_name"),
                {"db_name": "UsuariosDB"}
            )
            
            if result.fetchone() is None:
                # Cria o banco com autocommit
                with master_engine_autocommit.connect() as autocommit_conn:
                    autocommit_conn.execute(text("CREATE DATABASE [UsuariosDB]"))
                    print("✅ Banco UsuariosDB criado com sucesso!")
            else:
                print("ℹ️ Banco UsuariosDB já existe.")
        
        # Agora conecta ao banco da aplicação
        database_url = helper.to_sqlalchemy_url(connection_string, "UsuariosDB")
        print(f"🔗 Conectando ao banco da aplicação...")
        
        db_config = DatabaseConfig(database_url)
        
        # Cria as tabelas
        print("🏗️ Criando/verificando tabelas...")
        db_config.create_tables()
        
        # Testa uma query simples no banco da aplicação
        session = db_config.get_session()
        result = session.execute(text("SELECT COUNT(*) FROM usuarios"))
        count = result.fetchone()[0]
        print(f"📊 Tabela usuarios existe. Registros: {count}")
        session.close()
        
        print("🎉 Configuração do banco concluída com sucesso!")
        print("💡 Agora você pode executar a API com: python -m src.main")
        
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("💡 Instale as dependências: pip install -r requirements.txt")
        
    except Exception as e:
        print(f"❌ Erro ao conectar com SQL Server: {e}")
        print("🔍 Verifique se:")
        print("   - O SQL Server Express está rodando")
        print("   - O servidor HOME\\SQLEXPRESS está acessível")
        print("   - Você tem permissões para criar bancos de dados")
        print("   - O driver ODBC está instalado")


if __name__ == "__main__":
    test_sql_server_connection()