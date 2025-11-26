"""
Configuración de la base de datos
SQLAlchemy engine, session y base declarativa
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from .settings import settings

# Crear engine de SQLAlchemy
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # Verifica la conexión antes de usarla
    pool_size=10,  # Número de conexiones en el pool
    max_overflow=20,  # Conexiones adicionales permitidas
    echo=settings.debug,  # Log de SQL queries en modo debug
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False  # Prevenir que los objetos se expiren al cerrar sesión
)

# Base declarativa para los modelos
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency que proporciona una sesión de base de datos
    Se usa como dependency injection en FastAPI

    Ejemplo de uso:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Inicializa la base de datos
    Crea todas las tablas si no existen
    """
    # Importar todos los modelos aquí para que SQLAlchemy los registre
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


def close_db() -> None:
    """
    Cierra todas las conexiones de la base de datos
    """
    engine.dispose()
