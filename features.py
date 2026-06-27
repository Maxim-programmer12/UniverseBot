from aiogram import Router, types, Dispatcher
from aiogram.filters import Command
import datetime as dt
from deep_translator import GoogleTranslator
import httpx
from typing import *
from config import open_json, CONV_APIKEY
import asyncio
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from zxcvbn import zxcvbn

help_router = Router()
conv_val_router = Router()
gen_code_router = Router()

class AllStates(StatesGroup):
    start_gen_code = State()
    do_gen_code = State()

async def translate_text(lang: str, text: str) -> str:
    sup_langs = GoogleTranslator().get_supported_languages()

    if lang.lower() not in sup_langs:
        return f"Язык <b>{lang}</b> не существует/не поддерживается!\nДоступные языки:\n<b>{sup_langs[:20]} и др.</b>"
    translation = GoogleTranslator(source="auto", target=lang.lower()).translate(text)

    return f"<b>{translation}</b>" if translation else "К сожалению, не удалось перевести текст.\nПопробуй ещё раз!"

async def convertate_valute(data: Dict) -> Tuple[Dict, List]:
    valutes: Dict = await open_json("valutes.json")

    return {valutes.get(k): v for k, v in data.items() if valutes.get(k)}, [k for k, _ in data.items() if valutes.get(k)]

def include_all_router(dp: Dispatcher, routers: Union[List[Router], Tuple[Router]]) -> None:
    for router in routers:
        dp.include_router(router)

def make_code(action: str, len_code: int = 8, password: str = "") -> str:
    if action in ["1", "сгенерировать надёжный пароль"]:
        return "" # Генератор пароля сделать!
    else:
        scan_password = zxcvbn(password) if password else "нет"

        return f"Надёжность пароля(1 - ужасный, 4 - реальный мастхэв) <b>{password}</b>: <code>{scan_password['score']}/4</code>.\n", f"Время, нужное для взлома этого пароля: <code>{scan_password['crack_times_display']['online_throttling_100_per_hour']}</code>"

@help_router.message(Command("help"))
async def help(message: types.Message):
    url = "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=500"

    date = dt.datetime.now().date()
    parse_date = dt.datetime.strftime(date, "%d.%m.%Y")

    card_text = (
        "🔹<i><b>Функции и команды чат-бота</b></i>🔹\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "📖 <code>/help</code> -> помощь по командам в чат-боте.\n"
        "🔖<code>/translate [язык] [текст]</code> -> перевести текст (пример: /translate english привет, мир!).\n"
        "💱 <code>/convertate [валюта]</code> -> конвертировать валюту в основные единицы (пример: /convertate USD).\n"
        "🔑 <code>/gen_code</code> -> сгенерировать надёжный/проверить на надёжность пароль (стандартно 8).\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"Дата: <code>{parse_date}</code>."
    )

    await message.answer_photo(
        photo=url,
        caption=card_text
    )

@conv_val_router.message(Command("convertate"))
async def convertate_val(message: types.Message):
    args = message.text.split(" ")

    if len(args) < 2:
        await message.answer(f"<b>Ты ({message.from_user.first_name}) передал недостаточно аргументов!</b>\n"
                             "Надо так: <code>/convertate [валюта]</code>.")
        return
    this_val = args[1]
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"https://v6.exchangerate-api.com/v6/{CONV_APIKEY}/latest/{this_val}")
            all_info = list()

            data: Dict = response.json()["conversion_rates"]
            data.pop(this_val) if data.get(this_val) else None

            new_data = await convertate_valute(data)
            value, valute = new_data

            i = 0

            for k, v in value.items():
                all_info.append(f"<b>{valute[i]}</b> <i>({k})</i> -> <code>{v}</code> (<i>цена</i>)\n")
                i += 1
            await message.answer(f"Курс валюты <b>1 {this_val}</b>:\n\n{''.join(all_info)}")

        except httpx.HTTPStatusError:
            await message.answer(f"Произошла ошибка! Не удалось конвертировать валюту {this_val}.")

@gen_code_router.message(Command("gen_code"))
async def generate_code(message: types.Message, state: FSMContext):
    await message.reply("Хорошо, напиши на следующей строке, что ты хочешь сделать(цифру/текст):\n"
                        "1. <code>Сгенерировать надёжный пароль</code>;\n2. <code>Проверить надёжность пароля</code>.")
    
    await state.set_state(AllStates.start_gen_code)

@gen_code_router.message(AllStates.start_gen_code)
async def what_kind_of_text(message: types.Message, state: FSMContext):
    user_answer = message.text.lower()

    if user_answer in ["1", "сгенерировать надёжный пароль"]:
        text = "Функция на стадии разработки... 🛠️"

    if user_answer in ["2", "проверить надёжность пароля"]:
        text = "Отлично! Теперь напиши на следующей строке, какой пароль проверить на безопасность."
    await message.reply(text)

    await state.clear()
    await state.update_data(total_answer=user_answer)

    await state.set_state(AllStates.do_gen_code)

@gen_code_router.message(AllStates.do_gen_code)
async def secure_password(message: types.Message, state: FSMContext):
    password = message.text
    user_answer = (await state.get_data()).get("total_answer")

    if user_answer in ["1", "сгенерировать надёжный пароль"]:
        pass # Сделать логику генерации пароля!
    
    if user_answer in ["2", "проверить надёжность пароля"]:
        await message.answer("".join(make_code(action=user_answer, password=password)))
    await state.clear()

if __name__ == "__main__":
    print(asyncio.run(convertate_valute({'USD': 1, 'AED': 3.6725, 'AFN': 64.208, 'ALL': 82.3853, 'AMD': 368.3668, 'ANG': 1.79, 'AOA': 925.6328, 'ARS': 1430.8092, 'AUD': 1.4203, 'AWG': 1.79, 'AZN': 1.6995, 'BAM': 1.6909, 'BBD': 2.0, 'BDT': 122.9387, 'BGN': 1.6909, 'BHD': 0.376, 'BIF': 2989.4379, 'BMD': 1.0, 'BND': 1.2841, 'BOB': 6.9208, 'BRL': 5.0964, 'BSD': 1.0, 'BTN': 95.299, 'BWP': 13.9131, 'BYN': 2.7544, 'BZD': 2.0, 'CAD': 1.3982, 'CDF': 2279.341, 'CHF': 0.7967, 'CLF': 0.02296, 'CLP': 907.5581, 'CNH': 6.7626, 'CNY': 6.7817, 'COP': 3549.9337, 'CRC': 457.702, 'CUP': 24.0, 'CVE': 95.3274, 'CZK': 20.877, 'DJF': 177.721, 'DKK': 6.4508, 'DOP': 58.4335, 'DZD': 133.5222, 'EGP': 51.9806, 'ERN': 15.0, 'ETB': 157.7408, 'EUR': 0.8645, 'FJD': 2.2217, 'FKP': 0.7461, 'FOK': 6.4508, 'GBP': 0.7461, 'GEL': 2.6551, 'GGP': 0.7461, 'GHS': 11.2898, 'GIP': 0.7461, 'GMD': 74.1624, 'GNF': 8762.6043, 'GTQ': 7.6201, 'GYD': 209.0723, 'HKD': 7.8359, 'HNL': 26.7251, 'HRK': 6.5138, 'HTG': 130.5133, 'HUF': 304.865, 'IDR': 17853.6335, 'ILS': 2.9252, 'IMP': 0.7461, 'INR': 95.2997, 'IQD': 1311.0801, 'IRR': 1319759.4377, 'ISK': 124.36, 'JEP': 0.7461, 'JMD': 158.0991, 'JOD': 0.709, 'JPY': 160.2327, 'KES': 129.4065, 'KGS': 87.4641, 'KHR': 4032.6245, 'KID': 1.4203, 'KMF': 425.3208, 'KRW': 1517.253, 'KWD': 0.3083, 'KYD': 0.8333, 'KZT': 489.0085, 'LAK': 21969.4536, 'LBP': 89500.0, 'LKR': 332.4561, 'LRD': 182.0901, 'LSL': 16.2853, 'LYD': 6.3675, 'MAD': 9.2648, 'MDL': 17.3935, 'MGA': 4202.1333, 'MKD': 53.2777, 'MMK': 2100.7381, 'MNT': 3604.4501, 'MOP': 8.071, 'MRU': 40.0156, 'MUR': 47.6274, 'MVR': 15.4428, 'MWK': 1744.3791, 'MXN': 17.2285, 'MYR': 4.0581, 'MZN': 63.5774, 'NAD': 16.2853, 'NGN': 1359.4946, 'NIO': 36.7775, 'NOK': 9.516, 'NPR': 152.4784, 'NZD': 1.7154, 'OMR': 0.3845, 'PAB': 1.0, 'PEN': 3.3957, 'PGK': 4.408, 'PHP': 60.7863, 'PKR': 278.4281, 'PLN': 3.6682, 'PYG': 6150.3408, 'QAR': 3.64, 'RON': 4.5263, 'RSD': 101.4377, 'RUB': 72.4186, 'RWF': 1468.3221, 'SAR': 3.75, 'SBD': 8.0067, 'SCR': 14.6629, 'SDG': 508.4704, 'SEK': 9.4335, 'SGD': 1.2841, 'SHP': 0.7461, 'SLE': 24.5622, 'SLL': 24562.2426, 'SOS': 570.9835, 'SRD': 37.4561, 'SSP': 4711.7722, 'STN': 21.181, 'SYP': 113.8881, 'SZL': 16.2853, 'THB': 32.7314, 'TJS': 9.3071, 'TMT': 3.4997, 'TND': 2.9249, 'TOP': 2.3819, 'TRY': 46.2789, 'TTD': 6.7683, 'TVD': 1.4203, 'TWD': 31.6095, 'TZS': 2610.1883, 'UAH': 44.848, 'UGX': 3727.2941, 'UYU': 40.419, 'UZS': 12032.9134, 'VES': 587.4059, 'VND': 26191.9539, 'VUV': 119.3547, 'WST': 2.7132, 'XAF': 567.0944, 'XCD': 2.7, 'XCG': 1.79, 'XDR': 0.7319, 'XOF': 567.0944, 'XPF': 103.1661, 'YER': 238.469, 'ZAR': 16.2853, 'ZMW': 17.6081, 'ZWG': 26.7692, 'ZWL': 26.7692})))