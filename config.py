from pathlib import Path
from dotenv import load_dotenv
import os
from typing import *
import aiofiles
import json

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PASSW = os.getenv("DB_PASSWORD")
CONV_APIKEY = os.getenv("CONVAPIKEY")

def get_token() -> Union[str, None]:
    return os.getenv("TOKEN")

async def open_json(filename: str):
    try:
        async with aiofiles.open(BASE_DIR / filename, "r", encoding="utf-8") as f:
            file = await f.read()

            data = json.loads(file)
        return data
    
    except json.JSONDecodeError:
        print(f"Произошла ошибка! Не удалось открыть файл {filename}.")
# ━, ┃, 🔹.