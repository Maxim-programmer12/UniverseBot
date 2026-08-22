import asyncpg
import asyncio
from config import (
    DB_PASSW, 
    DB_HOST, 
    DB_PORT, 
    DB_USER,
    DB_DATAB,
    get_logger
)
from typing import (
    Tuple, 
    Union,
    List
)

async def crt_pool() -> asyncpg.Pool:
    "Создаёт пул соединений."
    return await asyncpg.create_pool(
            dsn=f"postgresql://{DB_USER}:{DB_PASSW}@{DB_HOST}:{DB_PORT}/{DB_DATAB}",
            min_size=5,
            max_size=10
        )

async def run_query(pool: asyncpg.Pool, sql: str, params: Tuple = (), fetch: bool = False) -> Union[asyncpg.Record, None]:
    async with pool.acquire() as conn:
        async with conn.transaction():
            try:
                if fetch:
                    return await conn.fetch(sql, *params)
                else:
                    await conn.execute(sql, *params)

            except Exception as e:
                get_logger().error(f"Произошла ошибка: {e}!")

async def init_db(pool: asyncpg.Pool) -> None:
    await run_query(
        pool,
        """CREATE TABLE IF NOT EXISTS users(
            id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            username VARCHAR(50) NOT NULL,
            user_id INTEGER UNIQUE
        );""")

async def insert_user(pool: asyncpg.Pool, user_id: int, username: str) -> None:
    await run_query(
        pool,
        """INSERT INTO users (user_id, username)
        VALUES ($1, $2);
        """, (user_id, username))

async def get_users_id(pool: asyncpg.Pool) -> List[Union[int, None]]:
    rows = await run_query(pool, 
                           "SELECT user_id FROM users",
                           fetch=True)
    
    return [row["user_id"] for row in rows] if rows else list()

async def main():
    pool = await crt_pool()
    # print(*(row[0] for row in await run_query(sql="SELECT 2 + 6;", fetch=True)))
    await init_db(pool)
    
    # await insert_user(pool, 45673920, "Alex")
    # await insert_user(pool, 67849385, "Alice")
    
    print(await get_users_id(pool))

if __name__ == "__main__":
    asyncio.run(main())