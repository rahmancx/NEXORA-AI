
import asyncio
import glob
import logging
import os
import re
import shutil
import tempfile

from urllib.parse import urlparse

import yt_dlp

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile
from aiogram.exceptions import TelegramNetworkError, TelegramAPIError


logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

# Allow up to 5 minutes for Telegram network requests.
session = AiohttpSession(timeout=300)
bot = Bot(token=BOT_TOKEN, session=session)

dp = Dispatcher()

MAX_FILE_SIZE = 45 * 1024 * 1024


def valid_instagram_url(url):
    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower().split(":")[0]

        return (
            host in ("instagram.com", "www.instagram.com")
            and re.match(
                r"^/(reel|reels|p|tv)/",
                parsed.path
            ) is not None
        )
    except Exception:
        return False


def download_reel(url, folder):
    options = {
        "format": "best[filesize<45000000]/best",
        "outtmpl": os.path.join(folder, "%(id)s.%(ext)s"),
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 45,
        "retries": 3,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

        files = glob.glob(
            os.path.join(folder, f"{info['id']}.*")
        )

        files = [
            f for f in files
            if os.path.isfile(f)
            and not f.endswith((".part", ".ytdl"))
        ]

        if not files:
            raise RuntimeError("Video file not found")

        filepath = max(files, key=os.path.getsize)

        if os.path.getsize(filepath) > MAX_FILE_SIZE:
            raise ValueError("VIDEO_TOO_LARGE")

        return filepath, info.get("title", "Instagram Reel")


@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        "🌐 Welcome to NEXORA AI!\n\n"
        "📥 Instagram Reels Downloader\n\n"
        "Send a public Instagram Reel link "
        "and I'll try to download it for you.\n\n"
        "Only public or authorized content is supported."
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "📌 How to use NEXORA:\n\n"
        "1. Copy an Instagram Reel link.\n"
        "2. Send it here.\n"
        "3. Wait for the video.\n\n"
        "Maximum video size: 45 MB."
    )


@dp.message()
async def handle_link(message: Message):

    url = (message.text or "").strip()

    if not valid_instagram_url(url):
        await message.answer(
            "❌ Please send a valid public Instagram Reel link."
        )
        return

    status = await message.answer(
        "⏳ Checking your Instagram video..."
    )

    folder = tempfile.mkdtemp(prefix="nexora_")

    try:
        await status.edit_text(
            "📥 Downloading your video...\nPlease wait."
        )

        filepath, title = await asyncio.to_thread(
            download_reel,
            url,
            folder
        )

        await status.edit_text(
            "📤 Download complete! Sending video...\n"
            "Please wait."
        )

        video = FSInputFile(
            filepath,
            filename="NEXORA_Reel.mp4",
            chunk_size=256 * 1024
        )

        await message.answer_video(
            video=video,
            caption="✅ Downloaded by NEXORA AI",
            supports_streaming=True
        )

        await status.edit_text(
            "✅ Your video was sent successfully!"
        )

    except ValueError as error:

        if str(error) == "VIDEO_TOO_LARGE":
            await status.edit_text(
                "⚠️ Video is larger than 45 MB.\n"
                "Please try a smaller video."
            )
        else:
            await status.edit_text(
                "❌ Video processing failed."
            )

    except TelegramNetworkError:

        logging.exception("Telegram network error")

        await status.edit_text(
            "⚠️ Telegram upload timed out.\n"
            "Please try again with a smaller video "
            "or a better connection."
        )

    except TelegramAPIError:

        logging.exception("Telegram API error")

        await status.edit_text(
            "❌ Telegram could not send this video.\n"
            "Please try another public Reel."
        )

    except Exception:

        logging.exception("Unexpected download error")

        await status.edit_text(
            "❌ Download failed.\n"
            "The video may be unavailable or "
            "Instagram may have blocked access."
        )

    finally:
        shutil.rmtree(folder, ignore_errors=True)


async def main():
    logging.info("NEXORA Reels Downloader is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
