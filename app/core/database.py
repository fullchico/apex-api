"""
Configuração de conexões com o banco de dados.
Implementa duas formas de conexão: SQLAlchemy ORM e psycopg2 nativo.
"""

import logging
from contextlib import contextmanager
from typing import Generator

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

# =============================================================================
# SQLAlchemy ORM
# =============================================================================

engine = create_engine(
    settings.database_url,
    pool_size=settings.DB_POOL_MIN,
    max_overflow=settings.DB_POOL_MAX - settings.DB_POOL_MIN,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)


@event.listens_for(engine, "connect")
def set_search_path(dbapi_connection, connection_record):
    """Configura o search_path em cada nova conexão do pool."""
    cursor = dbapi_connection.cursor()
    cursor.execute(f"SET search_path TO {settings.DB_SCHEMA}, public")
    cursor.close()
    dbapi_connection.commit()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency do FastAPI para obter sessão do banco.
    Gerencia o ciclo de vida da sessão automaticamente.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =============================================================================
# psycopg2 Nativo (Connection Pool)
# =============================================================================

connection_pool: pool.ThreadedConnectionPool | None = None


def init_connection_pool() -> None:
    """Inicializa o pool de conexões psycopg2."""
    global connection_pool
    try:
        connection_pool = pool.ThreadedConnectionPool(
            minconn=settings.DB_POOL_MIN,
            maxconn=settings.DB_POOL_MAX,
            **settings.database_url_psycopg2,
        )
        logger.info(
            f"Pool de conexões psycopg2 inicializado "
            f"(min={settings.DB_POOL_MIN}, max={settings.DB_POOL_MAX})"
        )
    except psycopg2.Error as e:
        logger.error(f"Erro ao criar pool de conexões: {e}")
        raise


def close_connection_pool() -> None:
    """Fecha o pool de conexões psycopg2."""
    global connection_pool
    if connection_pool:
        connection_pool.closeall()
        connection_pool = None
        logger.info("Pool de conexões psycopg2 fechado")


@contextmanager
def get_raw_connection() -> Generator[psycopg2.extensions.connection, None, None]:
    """
    Context manager para obter conexão raw do pool.
    Configura search_path e gerencia commit/rollback.
    
    IMPORTANTE: A transação deve ser commitada explicitamente pelo código que usa a conexão.
    """
    if connection_pool is None:
        raise RuntimeError("Pool de conexões não inicializado")

    conn = connection_pool.getconn()
    
    logger.info(f"🔵 Conexão obtida do pool")
    
    try:
        # Garantir que não está em autocommit
        conn.autocommit = False
        
        cursor = conn.cursor()
        cursor.execute(f"SET search_path TO {settings.DB_SCHEMA}, public")
        cursor.close()
        conn.commit()
        
        logger.info("🔵 Search path configurado. Entregando conexão ao código...")
        
        yield conn
        
        # NÃO fazer commit aqui - o código que usa a conexão é responsável pelo commit
        logger.info(f"🔵 Conexão retornada do código (após yield)")
        
    except Exception as e:
        logger.error(f"🔴 Exceção capturada no context manager! Tipo: {type(e).__name__}")
        if not conn.closed:
            logger.error(f"🔴 Executando ROLLBACK devido a exceção...")
            conn.rollback()
            logger.error(f"🔴 ROLLBACK concluído. Erro: {e}")
        raise
    finally:
        logger.info(f"🔵 Finally: Devolvendo conexão ao pool (closed={conn.closed})")
        if connection_pool and not conn.closed:
            connection_pool.putconn(conn)


def get_raw_connection_dependency() -> Generator[psycopg2.extensions.connection, None, None]:
    """
    Dependency do FastAPI para obter conexão raw.
    Usa o context manager get_raw_connection.
    """
    with get_raw_connection() as conn:
        yield conn


# =============================================================================
# Funções de Teste
# =============================================================================


def test_connection() -> dict:
    """
    Testa ambas as conexões (ORM e raw).
    Retorna status de cada conexão.
    """
    result = {"orm": False, "raw": False, "errors": []}

    # Testar SQLAlchemy ORM
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
            result["orm"] = True
            logger.info("Conexão SQLAlchemy ORM: OK")
    except Exception as e:
        error_msg = f"Erro SQLAlchemy ORM: {e}"
        result["errors"].append(error_msg)
        logger.error(error_msg)

    # Testar psycopg2 raw
    try:
        with get_raw_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            result["raw"] = True
            logger.info("Conexão psycopg2 raw: OK")
    except Exception as e:
        error_msg = f"Erro psycopg2 raw: {e}"
        result["errors"].append(error_msg)
        logger.error(error_msg)

    return result
