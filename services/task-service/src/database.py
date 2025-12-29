# [T010] Database Session Management
# SQLAlchemy session factory and database utilities

from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
import logging

from src.config import Settings

logger = logging.getLogger(__name__)

# Get database URL from settings
settings = Settings()

# Create engine
# NullPool: Don't use connection pooling (Dapr/container-native approach)
# connect_args: PostgreSQL-specific connection parameters
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=NullPool,
    connect_args={
        "connect_timeout": 10,
        "application_name": "phase-v-task-service",
    },
    echo=settings.LOG_LEVEL == "DEBUG",  # Log all SQL statements in debug mode
)

# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,  # Don't expire objects after commit
    autoflush=False,  # Explicit flush
    autocommit=False,  # Explicit commit
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection function for FastAPI routes.
    Provides a database session for the duration of the request.

    Yields:
        Session: SQLAlchemy database session

    Usage in FastAPI:
        @app.get("/tasks")
        def get_tasks(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database - create all tables.
    Should be called on application startup.
    """
    try:
        from src.models import Base

        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


def close_db() -> None:
    """
    Close database connection.
    Should be called on application shutdown.
    """
    try:
        engine.dispose()
        logger.info("Database connection closed")
    except Exception as e:
        logger.error(f"Error closing database connection: {e}")
        raise


class Database:
    """
    Database context manager for managing sessions outside of FastAPI routes.
    """

    def __init__(self):
        self.session: Session | None = None

    def __enter__(self) -> Session:
        """Enter context - create a new session"""
        self.session = SessionLocal()
        return self.session

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context - close session"""
        if exc_type:
            self.session.rollback()
        else:
            self.session.commit()
        self.session.close()

    @staticmethod
    def create_session() -> Session:
        """Create a new database session"""
        return SessionLocal()
