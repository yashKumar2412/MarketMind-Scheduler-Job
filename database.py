import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool

from models import Base

# Database connection string from environment variable
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://scheduler_user:scheduler_pass@localhost:5432/marketmind_db"
)

# Create engine with NullPool for Lambda (stateless connections)
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,
    echo=False
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """
    Get database session.
    For Lambda, create a new session for each invocation.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables.
    This should be run separately, not in Lambda.
    """
    Base.metadata.create_all(bind=engine)

