
import asyncio
import selectors

from sqlalchemy import text
from app.infrastructure.database.session import engine


async def test_connection():

    try:
        async with engine.connect() as connection:

            result = await connection.execute(text("SELECT 1"))

            print("Neon Database Connected Successfully!")
            print("Result:", result.scalar())

    except Exception as error:

        print("Database Connection Failed!")
        print(type(error).__name__, error)

    finally:
        await engine.dispose()


if __name__ == "__main__":

    asyncio.run(
        test_connection(),
        loop_factory=lambda: asyncio.SelectorEventLoop(
            selectors.SelectSelector()
        )
    )
