from pathlib import Path
from dotenv import load_dotenv
import os
from typing import *
import aiofiles
import json
import logging

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PASSW = os.getenv("DB_PASSWORD")
DB_PASSW2 = os.getenv("DB_PASSWORD2")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_PORT2 = int(os.getenv("DB_PORT2"))
DB_USER = os.getenv("DB_USER")
DB_DATAB = os.getenv("DB_DATAB")
CONV_APIKEY = os.getenv("CONVAPIKEY")
LOG_FILE = BASE_DIR / "logs.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s, [%(levelname)s] %(name)s: %(message)s\n",
    filename=LOG_FILE,
    encoding="utf-8"
)

def get_token() -> Union[str, None]:
    return os.getenv("TOKEN")

def get_logger() -> logging.Logger:
    return logging.getLogger(__name__)

async def open_json(filename: str) -> Union[List, Dict]:
    try:
        async with aiofiles.open(BASE_DIR / filename, "r", encoding="utf-8") as f:
            file = await f.read()

            data = json.loads(file)
        return data
    
    except json.JSONDecodeError:
        get_logger().error(f"Произошла ошибка! Не удалось открыть файл {filename}.")
# ━, ┃, 🔹, →.