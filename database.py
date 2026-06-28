import asyncpg
import asyncio
from config import (
    DB_PASSW, 
    DB_HOST, 
    DB_PORT, 
    DB_USER,
    DB_DATAB
)
from typing import Tuple, Union, Dict

async def run_query(sql: str, params: Tuple = (), fetch: bool = False) -> Union[Dict, None]:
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
            return await conn.fetch(sql, params) if params else await conn.fetch(sql)
        else:
            await conn.execute(sql, params) if params else await conn.execute(sql)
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
        );"""
    )

if __name__ == "__main__":
    print(*(row[0] for row in asyncio.run(run_query(sql="SELECT 2 + 6;", fetch=True))))
    asyncio.run(init_db())