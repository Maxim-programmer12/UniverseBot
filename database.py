import asyncpg
import asyncio
from config import (
    DB_PASSW, 
    DB_HOST, 
    DB_PORT, 
    DB_USER,
    DB_DATAB
)
from typing import Tuple, Union, List

async def run_query(sql: str, params: Tuple = (), fetch: bool = False) -> Union[asyncpg.Record, None]:
    conn = await asyncpg.connect(
        user=DB_USER,
        password=DB_PASSW,
        database=DB_DATAB,
        host=DB_HOST,
        port=DB_PORT
    )
    tr = conn.transaction()
    await tr.start()

    try:
        if fetch:
            return await conn.fetch(sql, *params)
        else:
            await conn.execute(sql, *params)
        await tr.commit()
        
    except Exception as e:
        print(f"Произошла ошибка: {e}!")
        await tr.rollback()

    finally:
        await conn.close()

async def init_db() -> None:
    await run_query(
        """CREATE TABLE IF NOT EXISTS users(
            id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            username VARCHAR(50) NOT NULL,
            user_id INTEGER UNIQUE
        );""")

async def insert_user(user_id: int, username: str) -> None:
    await run_query(
        """INSERT INTO users (user_id, username)
        VALUES ($1, $2);
        """, (user_id, username))

async def get_users_id() -> List[Union[int, None]]:
    rows = await run_query("SELECT user_id FROM users",
                           fetch=True)
    
    return [row["user_id"] for row in rows] if rows else list()

if __name__ == "__main__":
    # print(*(row[0] for row in asyncio.run(run_query(sql="SELECT 2 + 6;", fetch=True))))
    asyncio.run(init_db())

    # asyncio.run(insert_user(45673920, "Alex"))
    # asyncio.run(insert_user(67849385, "Alice"))

    print(asyncio.run(get_users_id()))