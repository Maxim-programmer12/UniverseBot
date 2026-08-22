from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.storage.base import DefaultKeyBuilder
from redis import Redis
import asyncio
from config import (
    get_token,
    DB_HOST,
    DB_PORT2,
    DB_PASSW2,
    get_logger
)
import features as ft
import database as db
import sys

TOKEN = get_token()
logger = get_logger()

redis_client = Redis(
    host=DB_HOST,
    port=DB_PORT2,
    db=0,
    password=DB_PASSW2
)

if redis_client:
    redis = RedisStorage(
        redis=redis_client,
        key_builder=DefaultKeyBuilder(
            prefix="fsm",
            with_bot_id=True,
            with_destiny=True
        )
    )
else:
    logger.critical("Произошла критическая ошибка! Не удалось подключиться к СУБД REDIS.")
    sys.exit(1)

    redis = None

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(redis=redis)

@dp.message(Command("start"))
async def start(message: types.Message) -> None:
    bot_user = await bot.get_me()

    await message.answer(f"Привет, {message.from_user.first_name}!\n"
                         f"Я чат-бот <i><b>{bot_user.first_name}</b></i> и я умею выполнять различные задачи.\n"
                         "Чтобы воспользоваться моим функционалом, напиши <i><b>/help.</b></i>")

@dp.message(Command("translate"))
async def translate(message: types.Message) -> None:
    args = message.text.split(" ")

    if len(args) < 3:
        await message.reply(f"Ошибка! <b>ты передал недостаточно информации!</b>\n"
                             "Формат: <i><b>/translate [язык] [текст]</b></i>.\n"
                             "Пример: <code>/translate english привет</code>.")
        return
    lang = args[1]
    trans_text = " ".join(args[2:])

    translation = await ft.translate_text(lang, trans_text)
    
    await message.answer(f"Результат перевода\n```Translate\n{translation}```",
                         parse_mode="Markdown")

async def main() -> None:
    pool = await db.crt_pool()

    await db.init_db(pool)
    ft.include_all_routers(dp, (ft.help_router, 
                                ft.conv_val_router, 
                                ft.gen_code_router, 
                                ft.randomiser,
                                ft.qr_code))

    try:
        await dp.start_polling(bot)

    finally:
        await pool.close()

if __name__ == "__main__":
    asyncio.run(main())