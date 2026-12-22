
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# Create database engine
engine = create_engine(
    settings.ASYNC_DATABASE_URL.replace("postgresql+asyncpg://", "postgresql+psycopg://", 1),
    pool_pre_ping=True,
    connect_args=settings.DATABASE_CONNECT_ARGS,
)


# Create database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


# Database dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
