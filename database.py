import asyncpg
import asyncio
from config import DB_PASSW
from typing import Tuple, Union, Dict

async def run_query(sql: str, params: Tuple = (), fetch: bool = False) -> Union[Dict, None]:
    conn = await asyncpg.connect(
        user="postgres",
        password=DB_PASSW,
        database="postgres",
        host="localhost",
        port="5444"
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
            id INTEGER PRIMARY KEY,
            username VARCHAR(50) NOT NULL,
            user_id INTEGER UNIQUE
        );"""
    )

if __name__ == "__main__":
    print(*(row[0] for row in asyncio.run(run_query(sql="SELECT 2 + 6;", fetch=True))))
    asyncio.run(init_db())