"""
Configuración base de SQLAlchemy y declaración de la base.
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from config import config

# Crear el engine de SQLAlchemy
engine = create_engine(
    config.get_db_connection_string(),
    pool_pre_ping=True,  # Verifica conexiones antes de usar
    pool_size=10,        # Tamaño del pool
    max_overflow=20,     # Conexiones adicionales
    echo=False           # Set True para ver las queries SQL
)

# Crear la sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para los modelos
Base = declarative_base()


def get_session():
    """
    Crea y retorna una nueva sesión de base de datos.
    
    Uso:
        session = get_session()
        try:
            # Operaciones con la sesión
            session.commit()
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
    
    Returns:
        Session: Nueva sesión de SQLAlchemy
    """
    return SessionLocal()


def init_db():
    """
    Inicializa la base de datos creando todas las tablas.
    Solo usar en desarrollo o si las tablas no existen.
    """
    Base.metadata.create_all(bind=engine)
