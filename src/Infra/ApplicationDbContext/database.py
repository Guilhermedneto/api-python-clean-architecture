from sqlalchemy import Column, String, Integer, create_engine, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.types import TypeDecorator, CHAR
from uuid import uuid4
import uuid

# Base para os modelos SQLAlchemy
Base = declarative_base()


class GUID(TypeDecorator):
    """
    Tipo UUID que funciona tanto para PostgreSQL quanto SQL Server.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'mssql':
            return dialect.type_descriptor(UNIQUEIDENTIFIER())
        else:
            return dialect.type_descriptor(PG_UUID(as_uuid=True))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'mssql':
            return str(value)
        else:
            return value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            if not isinstance(value, uuid.UUID):
                return uuid.UUID(value)
            return value


class UsuarioModel(Base):
    """
    Modelo SQLAlchemy para a tabela de usuários.
    
    Esta classe representa a estrutura da tabela usuarios no banco de dados.
    """
    __tablename__ = "usuarios"
    
    # UUID que funciona tanto para PostgreSQL quanto SQL Server
    id = Column(GUID(), primary_key=True, default=uuid4, nullable=False)
    nome = Column(String(200), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    idade = Column(Integer, nullable=False)
    
    def __repr__(self):
        return f"<UsuarioModel(id={self.id}, nome='{self.nome}', email='{self.email}', idade={self.idade})>"


class DatabaseConfig:
    """
    Configuração do banco de dados.
    
    Gerencia a conexão e sessões do SQLAlchemy.
    """
    
    def __init__(self, database_url: str = "sqlite:///./usuarios.db"):
        """
        Inicializa a configuração do banco.
        
        Args:
            database_url: URL de conexão com o banco de dados
        """
        self.database_url = database_url
        self.is_sql_server = database_url.startswith("mssql")
        
        # Configurações específicas por tipo de banco
        if database_url.startswith("sqlite"):
            self.engine = create_engine(
                database_url,
                connect_args={"check_same_thread": False},
                echo=False  # Mude para True para ver as queries SQL
            )
        elif self.is_sql_server:
            self.engine = create_engine(
                database_url,
                echo=True,  # Mude para True para ver as queries SQL
                pool_pre_ping=True,  # Verifica conexões antes de usar
                pool_recycle=3600,   # Recicla conexões a cada hora
            )
        else:
            self.engine = create_engine(database_url, echo=False)
        
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_database_if_not_exists(self, database_name: str = "UsuariosDB"):
        """
        Cria o banco de dados se ele não existir (apenas para SQL Server).
        
        Args:
            database_name: Nome do banco de dados a ser criado
        """
        if not self.is_sql_server:
            return  # SQLite cria automaticamente
        
        try:
            # Para SQL Server, precisamos conectar ao master primeiro
            master_url = self.database_url.replace(f"/{database_name}", "/master")
            master_engine = create_engine(master_url)
            
            with master_engine.connect() as conn:
                # Verifica se o banco existe
                result = conn.execute(
                    text("SELECT database_id FROM sys.databases WHERE name = :db_name"),
                    {"db_name": database_name}
                )
                
                if result.fetchone() is None:
                    # Cria o banco se não existir
                    conn.execute(text(f"CREATE DATABASE [{database_name}]"))
                    conn.commit()
                    print(f"✅ Banco de dados '{database_name}' criado com sucesso!")
                else:
                    print(f"ℹ️ Banco de dados '{database_name}' já existe.")
                    
        except Exception as e:
            print(f"⚠️ Erro ao criar banco de dados: {e}")
            # Continua mesmo se houver erro, talvez o banco já exista
    
    def create_tables(self):
        """Cria todas as tabelas no banco de dados."""
        # Se for SQL Server, tenta criar o banco primeiro
        if self.is_sql_server:
            self.create_database_if_not_exists()
        
        Base.metadata.create_all(bind=self.engine)
        print("✅ Tabelas criadas/verificadas com sucesso!")
    
    def get_session(self):
        """
        Obtém uma nova sessão do banco de dados.
        
        Returns:
            Session: Nova sessão do SQLAlchemy
        """
        return self.SessionLocal()
    
    def get_db_session(self):
        """
        Generator que fornece uma sessão de banco de dados com cleanup automático.
        Usado para dependency injection no FastAPI.
        
        Yields:
            Session: Sessão do banco de dados
        """
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()


# Instância global da configuração (será inicializada no main)
db_config: DatabaseConfig = None


def initialize_database(database_url: str = "sqlite:///./usuarios.db"):
    """
    Inicializa a configuração global do banco de dados.
    
    Args:
        database_url: URL de conexão com o banco
    """
    global db_config
    db_config = DatabaseConfig(database_url)
    db_config.create_tables()


def get_database_config() -> DatabaseConfig:
    """
    Obtém a instância da configuração do banco.
    
    Returns:
        DatabaseConfig: A configuração do banco
        
    Raises:
        RuntimeError: Se o banco não foi inicializado
    """
    if db_config is None:
        raise RuntimeError("Banco de dados não foi inicializado. Chame initialize_database() primeiro.")
    return db_config