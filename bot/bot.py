"""
Минимальный бот-лаунчер для Mini App.
Задачи бота:
  • /start — приветствие и кнопка «Открыть магазин» (Web App);
  • кнопка-меню рядом с полем ввода, открывающая Mini App;
  • заготовка для уведомлений о статусе заказа (notify_order_status).
Сам магазин (каталог, корзина, оплата) живёт во фронтенде Mini App,
бот его лишь открывает и шлёт уведомления.
"""
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Message,
    WebAppInfo,
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://your-miniapp-domain")

if not BOT_TOKEN or BOT_TOKEN == "123456:CHANGE_ME":
    raise SystemExit("Задайте реальный TELEGRAM_BOT_TOKEN в .env")

bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🌷 Открыть магазин", web_app=WebAppInfo(url=WEBAPP_URL))
    ]])
    await message.answer(
        "Привет! Это магазин цветов 🌸\n"
        "Нажмите кнопку ниже, чтобы открыть каталог, собрать букет и оформить доставку.",
        reply_markup=kb,
    )


@dp.message(F.text == "магазин")
async def open_shop(message: Message):
    await start(message)


async def notify_order_status(chat_id: int, order_id: int, status_text: str):
    """Вызывается бэкендом/воркером при смене статуса заказа."""
    await bot.send_message(chat_id, f"Заказ #{order_id}: {status_text}")


async def main():
    # Кнопка-меню (слева от поля ввода) открывает Mini App у всех пользователей.
    await bot.set_chat_menu_button(
        menu_button=MenuButtonWebApp(text="Магазин", web_app=WebAppInfo(url=WEBAPP_URL))
    )
    logging.info("Бот запущен. Web App: %s", WEBAPP_URL)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
