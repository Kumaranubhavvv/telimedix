
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

from app.core.config import settings
from app.infrastructure.database.base import Base

# Import all models for Alembic metadata registration
from app.models.user import User
from app.models.refresh_session import (
    RefreshSession,
    PasswordResetToken,
)


# Alembic configuration
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# SQLAlchemy metadata
target_metadata = Base.metadata


# --------------------------------
# OFFLINE MIGRATIONS
# --------------------------------

def run_migrations_offline() -> None:

    url = settings.ASYNC_DATABASE_URL

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# --------------------------------
# ONLINE MIGRATIONS
# --------------------------------

def do_run_migrations(connection) -> None:

    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:

    configuration = config.get_section(
        config.config_ini_section,
        {},
    )

    configuration["sqlalchemy.url"] = settings.ASYNC_DATABASE_URL

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args=settings.DATABASE_CONNECT_ARGS,
    )

    try:
        async with connectable.connect() as connection:

            await connection.run_sync(
                do_run_migrations
            )

    finally:
        await connectable.dispose()


def run_migrations_online() -> None:

    asyncio.run(
        run_async_migrations()
    )


# --------------------------------
# MIGRATION ENTRY POINT
# --------------------------------

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
