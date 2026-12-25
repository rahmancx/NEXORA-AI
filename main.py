
import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from openai import AsyncOpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is missing")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ai = AsyncOpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """
You are NEXORA AI, a powerful and friendly global AI assistant.

You support four languages:
Persian, Dari, English, and Turkish.

Always detect the user's language and respond in that language.

Be helpful, accurate, clear, and friendly.
You can help with writing, translation, learning,
business, shopping research, productivity, and general questions.

Never claim to have completed an action that you cannot perform.
"""

WELCOME_TEXT = """
🌐 Welcome to NEXORA AI!

Your Smart All-in-One Assistant.

✨ AI Assistant
🛍 Smart Shopping
💼 Business Management
📝 Content Creation
📅 Personal Productivity

Send me any message to begin!
"""


@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(WELCOME_TEXT)


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "🤖 NEXORA AI Help\n\n"
        "Send any message to chat with AI.\n"
        "/language - Change language\n"
        "/account - My account\n"
        "/plans - Subscription plans"
    )


@dp.message(Command("language"))
async def language_command(message: Message):
    await message.answer(
        "🌍 Supported languages:\n"
        "🇮🇷 فارسی\n"
        "🇦🇫 دری\n"
        "🇬🇧 English\n"
        "🇹🇷 Türkçe\n\n"
        "The assistant automatically detects your language."
    )


@dp.message(Command("account"))
async def account_command(message: Message):
    await message.answer(
        f"👤 Your NEXORA AI account\n"
        f"Telegram ID: {message.from_user.id}\n"
        "Plan: Free"
    )


@dp.message(Command("plans"))
async def plans_command(message: Message):
    await message.answer(
        "💎 NEXORA AI Plans\n\n"
        "🆓 Free\n"
        "⭐ Plus\n"
        "🚀 Pro\n"
        "🏢 Business\n\n"
        "Subscription options are coming soon."
    )


@dp.message()
async def ai_chat(message: Message):
    user_text = message.text

    if not user_text:
        await message.answer(
            "For now, please send a text message."
        )
        return

    status = await message.answer("✨ NEXORA AI is thinking...")

    try:
        response = await ai.responses.create(
            model="gpt-4.1-mini",
            instructions=SYSTEM_PROMPT,
            input=user_text,
            max_output_tokens=700,
        )

        answer = response.output_text

        if not answer:
            answer = "I couldn't generate a response. Please try again."

        await status.edit_text(answer[:4000])

    except Exception as error:
        print(f"OpenAI error: {error}")
        await status.edit_text(
            "⚠️ Sorry, something went wrong. Please try again later."
        )


async def main():
    print("NEXORA AI is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
