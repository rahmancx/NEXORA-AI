
import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not configured")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


WELCOME_TEXT = """
🌐 Welcome to NEXORA AI!

Your Smart All-in-One Assistant.

✨ AI Assistant
🛍 Smart Shopping
💼 Business Management
📝 Content Creation
📅 Personal Productivity

Choose a command to get started.

/help - Help
/language - Change language
/account - My account
/plans - Subscription plans
"""


@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(WELCOME_TEXT)


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "🤖 NEXORA AI Help\n\n"
        "Use /start to begin.\n"
        "Use /language to change language.\n"
        "Use /account to view your account.\n"
        "Use /plans to view subscription plans."
    )


@dp.message(Command("language"))
async def language_command(message: Message):
    await message.answer(
        "🌍 Language selection\n\n"
        "Persian: فارسی\n"
        "Dari: دری\n"
        "English: English\n"
        "Turkish: Türkçe\n\n"
        "Language settings will be activated soon."
    )


@dp.message(Command("account"))
async def account_command(message: Message):
    await message.answer(
        "👤 Your NEXORA AI account\n\n"
        f"Telegram ID: {message.from_user.id}\n"
        "Plan: Free"
    )


@dp.message(Command("plans"))
async def plans_command(message: Message):
    await message.answer(
        "💎 NEXORA AI Plans\n\n"
        "🆓 Free - Basic access\n"
        "⭐ Plus - More AI usage\n"
        "🚀 Pro - Advanced features\n"
        "🏢 Business - Business tools\n\n"
        "Paid plans will be activated soon."
    )


async def main():
    print("NEXORA AI is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
