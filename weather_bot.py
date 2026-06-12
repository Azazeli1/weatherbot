import asyncio
import logging
from datetime import datetime
import aiohttp
import pytz
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.bot import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession

TOKEN = "8025382935:AAH5GobhTTWDDkaonPvFVyhqKBQTboE_kOs"
CHANNEL_ID = -1002650500666
CITY_NAME = "Chișinău"
LAT, LON = 47.0105, 28.8638
TIMEZONE = pytz.timezone("Europe/Chisinau")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode="HTML"),
    session=AiohttpSession()
)
dp = Dispatcher()

async def get_weather():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LAT,
        "longitude": LON,
        "current_weather": "true",
        "timezone": "auto"
    }
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        async with session.get(url, params=params) as r:
            data = await r.json()
    cw = data.get("current_weather", {})
    temp = cw.get("temperature")
    wind = cw.get("windspeed")
    code = cw.get("weathercode")
    desc_map = {
        0: "Ясно ☀️", 1: "Малооблачно 🌤️", 2: "Облачно ⛅", 3: "Пасмурно ☁️",
        45: "Туман 🌫️", 48: "Иней 🌫️", 51: "Морось 🌦️", 61: "Дождь ☔",
        71: "Снег ❄️", 80: "Ливень 🌧️", 95: "Гроза ⛈️"
    }
    desc = desc_map.get(code, "Погода неизвестна 🌍")
    now = datetime.now(TIMEZONE).strftime("%H:%M")
    return (
        f"<b>🌍 Погода в {CITY_NAME}</b>\n"
        f"🌡 Температура: <b>{temp}°C</b>\n"
        f"🌥 Состояние: {desc}\n"
        f"💨 Ветер: {wind} м/с\n"
        f"🕐 Обновлено: {now}"
    )

def weather_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌤 Обновить погоду", callback_data="get_weather")]
    ])

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        "👋 Привет! Я бот погоды для Кишинёва.\n\n"
        "📢 Прогноз публикуется в канале в <b>09:00, 15:00 и 20:00</b>\n"
        "Или нажми кнопку ниже — узнай прямо сейчас!",
        reply_markup=weather_keyboard()
    )

@dp.message(Command("now"))
async def now_cmd(message: types.Message):
    weather = await get_weather()
    await message.answer(weather, reply_markup=weather_keyboard())

@dp.callback_query(F.data == "get_weather")
async def weather_callback(callback: types.CallbackQuery):
    await callback.answer()
    weather = await get_weather()
    await callback.message.edit_text(weather, reply_markup=weather_keyboard())

last_sent = None

async def scheduler():
    global last_sent
    while True:
        now = datetime.now(TIMEZONE).strftime("%H:%M")
        if now in ["09:00", "15:00", "20:00"]:
            if last_sent != now:
                weather = await get_weather()
                await bot.send_message(CHANNEL_ID, weather)
                last_sent = now
                logger.info(f"Погода отправлена в канал в {now}")
        await asyncio.sleep(20)

async def main():
    logger.info("Bot started")
    asyncio.create_task(scheduler())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())