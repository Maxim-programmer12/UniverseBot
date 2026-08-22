from aiogram import Router, types, Dispatcher, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import datetime as dt
from deep_translator import GoogleTranslator
import httpx
from typing import *
from config import (
    open_json, 
    CONV_APIKEY
)
import asyncio
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from zxcvbn import zxcvbn
import string
import secrets
import re
import random
from io import BytesIO
import qrcode
from PIL import Image
from aiogram.types import BufferedInputFile

help_router = Router()
conv_val_router = Router()
gen_code_router = Router()
randomiser = Router()
qr_code = Router()

current_numbers = ["16", "20", "24", "32"]

class AllStates(StatesGroup):
    do_gen_code = State()

async def translate_text(lang: str, text: str) -> str:
    sup_langs = GoogleTranslator().get_supported_languages()

    if lang.lower() not in sup_langs:
        return f"Язык {lang} не существует/не поддерживается!\nДоступные языки ниже\n{', '.join(sup_langs[:20])} и др."
    translation = GoogleTranslator(source="auto", target=lang.lower()).translate(text)

    return f"{translation}" if translation else "К сожалению, не удалось перевести текст.\nПопробуй ещё раз!"

async def _convert_valute(data: Dict) -> Tuple[Dict, List]:
    """Возвращает словарь цен и список валют в кортеже."""
    valutes: Dict = await open_json("valutes.json")

    return {valutes.get(k): v for k, v in data.items() if valutes.get(k)}, [k for k, _ in data.items() if valutes.get(k)]

def include_all_routers(dp: Dispatcher, routers: Union[List[Router], Tuple[Router]]) -> None:
    for router in routers:
        dp.include_router(router)

def _make_code(action: str, password: str = "", length: int = 16) -> str:
    if action == "generate_passw":
        symbols = string.ascii_letters + string.digits + "!#$%&^_-"

        text = f"<code>{''.join((secrets.choice(symbols) for _ in range(length)))}</code>\n<i><b>Никогда не используйте один и тот же пароль на сайтах!</b></i>"
    else:
        scan_password = zxcvbn(password) if password else "нет"

        text = f"Надёжность пароля <b>{password}</b>\n<code>{scan_password['score']}/4 (1 - ужасный, 4 - реальный мастхэв)</code>.\n", f"Время, нужное для взлома этого пароля\n<code>{scan_password['crack_times_display']['online_throttling_100_per_hour']}</code>"
    return text

def make_qrcode(data: str) -> BytesIO:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white",
    ).convert("RGBA")

    gradient = Image.new("RGBA", img.size)
    width, height = img.size

    for x in range(width):
        r = int(255 * x / (width - 1))
        b = int(255 * (1 - x / (width - 1)))

        for y in range(height):
            gradient.putpixel((x, y), (r, 0, b, 255))
    mask = img.convert("L").point(lambda p: 255 - p)

    final = Image.new("RGBA", img.size, "white")
    final.paste(gradient, mask=mask)

    buffer = BytesIO()
    final.save(buffer, format="PNG")
    buffer.seek(0)

    return buffer

@help_router.message(Command("help"))
async def help(message: types.Message) -> None:
    url = "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=500"

    date = dt.datetime.now().date()
    parse_date = dt.datetime.strftime(date, "%d.%m.%Y")

    card_text = (
        "🔹 <i><b>Функции и команды чат-бота</b></i> 🔹\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "📖 <code>/help</code> → помощь по командам в чат-боте\n"
        "🔖 <code>/translate [язык] [текст]</code> → перевести текст\n"
        "💱 <code>/convert [валюта]</code> → конвертировать валюту в основные единицы\n"
        "🔑 <code>/gen_code</code> → сгенерировать надёжный/проверить на надёжность пароль\n"
        "📋 <code>/rand предмет_1 предмет_2</code> → выдать рандомный предмет со списка\n"
        "📝 <code>/qr_code [текст/ссылка]</code> → сгенерировать QR-код на текст/ссылку\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"Дата: <code>{parse_date}</code>"
    )

    await message.answer_photo(
        photo=url,
        caption=card_text
    )

@conv_val_router.message(Command("convert"))
async def convert_val(message: types.Message) -> None:
    args = message.text.split(" ")

    if len(args) < 2:
        await message.reply(f"Ошибка! <b>ты передал недостаточно информации!</b>\n"
                             "Формат: <i><b>/convert [валюта]</b></i>.\n"
                             "Пример: <code>/convert USD</code>")
        return
    this_val = args[1]
    
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            response = await client.get(f"https://v6.exchangerate-api.com/v6/{CONV_APIKEY}/latest/{this_val}")
            response.raise_for_status()
            
            all_info = list()

            data: Dict = response.json()["conversion_rates"]
            
            if data.get("error-type") == "unsupported-code":
                await message.answer(f"К сожалению, <b>не существует/поддерживается валюта {this_val}</b>! Попробуй заново.")
                return
            data.pop(this_val) if data.get(this_val) else None

            new_data = await _convert_valute(data)
            value, valute = new_data

            i = 0

            for _, v in value.items():
                all_info.append(f"{valute[i]} → {v}\n")
                i += 1
            await message.answer(f"Курс валюты 1 {this_val}\n```Convert\n{''.join(all_info)}```",
                                 parse_mode="Markdown")

        except httpx.HTTPStatusError:
            await message.answer(f"Произошла ошибка! <b>Не удалось конвертировать валюту {this_val}</b>.")

@gen_code_router.message(Command("gen_code"))
async def generate_code(message: types.Message) -> None:
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text="Сгенерировать надёжный пароль", callback_data="generate_passw")
    keyboard.button(text="Проверить надёжность пароля", callback_data="secure_passw")

    keyboard.adjust(1)

    await message.answer(text="⬇️ Выбери команду ниже", reply_markup=keyboard.as_markup())

@gen_code_router.callback_query(F.data.in_({"generate_passw", "secure_passw"}))
async def what_exactly(callback: types.CallbackQuery, state: FSMContext) -> None:
    await callback.answer()

    if callback.data == "secure_passw":
        await callback.message.answer("Отлично! Теперь <b>напиши пароль</b>, который нужно <b>проверить на безопасность</b>.")

        await state.set_state(AllStates.do_gen_code)
        await state.update_data(total_answer=callback.data)
    else:
        keyboard = InlineKeyboardBuilder()

        for s in current_numbers:
            keyboard.button(text=s, callback_data=f"len_{s}")
        keyboard.adjust(2)

        await callback.message.answer(text="Отлично! Теперь выбери <b>длину</b> своего <b>пароля</b> ниже ⬇️",
                                      reply_markup=keyboard.as_markup())

@gen_code_router.callback_query(F.data.in_({f"len_{i}" for i in current_numbers}))
async def length_of_password(callback: types.CallbackQuery) -> None:
    await callback.answer()

    length = int(re.search(r"\d+", callback.data).group())

    await callback.message.answer(f"Сгенерирован надёжный пароль → {_make_code(action='generate_passw', length=length)}")

@gen_code_router.message(AllStates.do_gen_code)
async def secure_password(message: types.Message, state: FSMContext) -> None:
    password = message.text
    user_answer = (await state.get_data()).get("total_answer")

    if user_answer == "secure_passw":
        await message.answer("".join(_make_code(action=user_answer, password=password)))
    else:
        await message.answer("😯 Удивительно, ты использовал команду, которой не существует)!")
    await state.clear()

@randomiser.message(Command("rand"))
async def randomiser_list(message: types.Message) -> None:
    text = re.sub(r"\s{2,}", " ", message.text.strip())

    lst = text.split(" ")[1:]

    if len(lst) < 2:
        await message.answer(
            "😯 Ой, не удалось выдать рандомный предмет из списка.\n"
            "✍️ Попробуй написать команду вида <code>/rand предмет_1 предмет_2</code>.")
        return
    await message.answer(f"❓ Рандомный предмет\n ↓\n <code><b>{random.choice(lst)}</b></code>")

@qr_code.message(Command("qr_code"))
async def send_qrcode(message: types.Message) -> None:
    args = message.text.split(" ")

    if len(args) < 2:
        await message.answer("😯 Ой, не удалось сгенерировать QR-код." 
                             "Попробуй заново написать по шаблону <code>/qr_code [текст/ссылка]</code>.")
        return
    res = make_qrcode(args[:1])

    await message.answer_photo(
        photo=BufferedInputFile(
            file=res.getvalue(),
            filename="qrcode.png"
        ),
        caption="✨ Сгенерирован QR-код"
    )

if __name__ == "__main__":
    print(asyncio.run(_convert_valute({'USD': 1, 'AED': 3.6725, 'AFN': 64.208, 'ALL': 82.3853, 'AMD': 368.3668, 'ANG': 1.79, 'AOA': 925.6328, 'ARS': 1430.8092, 'AUD': 1.4203, 'AWG': 1.79, 'AZN': 1.6995, 'BAM': 1.6909, 'BBD': 2.0, 'BDT': 122.9387, 'BGN': 1.6909, 'BHD': 0.376, 'BIF': 2989.4379, 'BMD': 1.0, 'BND': 1.2841, 'BOB': 6.9208, 'BRL': 5.0964, 'BSD': 1.0, 'BTN': 95.299, 'BWP': 13.9131, 'BYN': 2.7544, 'BZD': 2.0, 'CAD': 1.3982, 'CDF': 2279.341, 'CHF': 0.7967, 'CLF': 0.02296, 'CLP': 907.5581, 'CNH': 6.7626, 'CNY': 6.7817, 'COP': 3549.9337, 'CRC': 457.702, 'CUP': 24.0, 'CVE': 95.3274, 'CZK': 20.877, 'DJF': 177.721, 'DKK': 6.4508, 'DOP': 58.4335, 'DZD': 133.5222, 'EGP': 51.9806, 'ERN': 15.0, 'ETB': 157.7408, 'EUR': 0.8645, 'FJD': 2.2217, 'FKP': 0.7461, 'FOK': 6.4508, 'GBP': 0.7461, 'GEL': 2.6551, 'GGP': 0.7461, 'GHS': 11.2898, 'GIP': 0.7461, 'GMD': 74.1624, 'GNF': 8762.6043, 'GTQ': 7.6201, 'GYD': 209.0723, 'HKD': 7.8359, 'HNL': 26.7251, 'HRK': 6.5138, 'HTG': 130.5133, 'HUF': 304.865, 'IDR': 17853.6335, 'ILS': 2.9252, 'IMP': 0.7461, 'INR': 95.2997, 'IQD': 1311.0801, 'IRR': 1319759.4377, 'ISK': 124.36, 'JEP': 0.7461, 'JMD': 158.0991, 'JOD': 0.709, 'JPY': 160.2327, 'KES': 129.4065, 'KGS': 87.4641, 'KHR': 4032.6245, 'KID': 1.4203, 'KMF': 425.3208, 'KRW': 1517.253, 'KWD': 0.3083, 'KYD': 0.8333, 'KZT': 489.0085, 'LAK': 21969.4536, 'LBP': 89500.0, 'LKR': 332.4561, 'LRD': 182.0901, 'LSL': 16.2853, 'LYD': 6.3675, 'MAD': 9.2648, 'MDL': 17.3935, 'MGA': 4202.1333, 'MKD': 53.2777, 'MMK': 2100.7381, 'MNT': 3604.4501, 'MOP': 8.071, 'MRU': 40.0156, 'MUR': 47.6274, 'MVR': 15.4428, 'MWK': 1744.3791, 'MXN': 17.2285, 'MYR': 4.0581, 'MZN': 63.5774, 'NAD': 16.2853, 'NGN': 1359.4946, 'NIO': 36.7775, 'NOK': 9.516, 'NPR': 152.4784, 'NZD': 1.7154, 'OMR': 0.3845, 'PAB': 1.0, 'PEN': 3.3957, 'PGK': 4.408, 'PHP': 60.7863, 'PKR': 278.4281, 'PLN': 3.6682, 'PYG': 6150.3408, 'QAR': 3.64, 'RON': 4.5263, 'RSD': 101.4377, 'RUB': 72.4186, 'RWF': 1468.3221, 'SAR': 3.75, 'SBD': 8.0067, 'SCR': 14.6629, 'SDG': 508.4704, 'SEK': 9.4335, 'SGD': 1.2841, 'SHP': 0.7461, 'SLE': 24.5622, 'SLL': 24562.2426, 'SOS': 570.9835, 'SRD': 37.4561, 'SSP': 4711.7722, 'STN': 21.181, 'SYP': 113.8881, 'SZL': 16.2853, 'THB': 32.7314, 'TJS': 9.3071, 'TMT': 3.4997, 'TND': 2.9249, 'TOP': 2.3819, 'TRY': 46.2789, 'TTD': 6.7683, 'TVD': 1.4203, 'TWD': 31.6095, 'TZS': 2610.1883, 'UAH': 44.848, 'UGX': 3727.2941, 'UYU': 40.419, 'UZS': 12032.9134, 'VES': 587.4059, 'VND': 26191.9539, 'VUV': 119.3547, 'WST': 2.7132, 'XAF': 567.0944, 'XCD': 2.7, 'XCG': 1.79, 'XDR': 0.7319, 'XOF': 567.0944, 'XPF': 103.1661, 'YER': 238.469, 'ZAR': 16.2853, 'ZMW': 17.6081, 'ZWG': 26.7692, 'ZWL': 26.7692})))