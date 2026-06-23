from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
import asyncio
from config import (
    get_token
)
import feauteres as ft

TOKEN = get_token()

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    bot_user = await bot.get_me()

    await message.answer(f"Привет, {message.from_user.first_name}!\n"
                         f"Я чат-бот <i><b>{bot_user.first_name}</b></i> и я умею выполнять различные задачи.\n"
                         "Чтобы воспользоваться моим функционалом, напиши <i><b>/help.</b></i>")

@dp.message(Command("translate"))
async def translate(message: types.Message):
    args = message.text.split(" ")

    if len(args) < 3:
        await message.reply(f"Ошибка: <b>ты передал недостаточно аргументов!</b>\n"
                             "Надо так: <i><b>/translate [язык] [текст]</b></i>.")
        return
    lang = args[1]
    trans_text = " ".join(args[2:])

    translation = await ft.translate_text(lang, trans_text)
    
    await message.answer(f"Результат перевода\n{' '*17}⬇️\n{translation}")

async def main():
    ft.include_all_router(dp, (ft.help_router, ft.conv_val_router, ft.gen_code_router))

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())