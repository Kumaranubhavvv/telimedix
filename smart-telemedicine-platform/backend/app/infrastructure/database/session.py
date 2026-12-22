
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.core.config import settings


# 1. Create asynchronous database engine
engine = create_async_engine(
    settings.ASYNC_DATABASE_URL,
    connect_args=settings.DATABASE_CONNECT_ARGS,
    echo=False,
    poolclass=NullPool,
)


# 2. Create asynchronous session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


# 3. FastAPI database dependency
async def get_db() -> AsyncGenerator[AsyncSession, None]:

    async with AsyncSessionLocal() as session:
        try:
            yield session

        except Exception:
            await session.rollback()
            raise
