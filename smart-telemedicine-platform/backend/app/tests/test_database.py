
import pytest
from contextlib import aclosing
from sqlalchemy import text

from app.infrastructure.database.session import (
    engine,
    AsyncSessionLocal,
    get_db,
)


@pytest.mark.asyncio
async def test_database_connection():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))
        assert result.scalar() == 1


@pytest.mark.asyncio
async def test_async_session_local():
    async with AsyncSessionLocal() as session:
        result = await session.execute(text("SELECT 1"))
        assert result.scalar() == 1


@pytest.mark.asyncio
async def test_get_db_dependency():
    async with aclosing(get_db()) as db_generator:
        session = await anext(db_generator)

        result = await session.execute(text("SELECT 1"))

        assert result.scalar() == 1
