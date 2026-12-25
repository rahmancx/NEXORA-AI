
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
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

MAX_FILE_SIZE = 45 * 1024 * 1024


def valid_instagram_url(url):
    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower().split(":")[0]

        return (
            host in ("instagram.com", "www.instagram.com")
            and re.match(r"^/(reel|reels|p|tv)/", parsed.path)
            is not None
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
        "socket_timeout": 30,
        "retries": 2,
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
            raise RuntimeError("Downloaded video file not found")

        filepath = max(files, key=os.path.getsize)

        if os.path.getsize(filepath) > MAX_FILE_SIZE:
            raise ValueError("VIDEO_TOO_LARGE")

        return filepath, info.get("title", "Instagram Reel")


@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        "🌐 Welcome to NEXORA AI!\n\n"
        "📥 Instagram Reels Downloader\n\n"
        "Send me a public Instagram Reel link "
        "and I'll try to download the video for you.\n\n"
        "Only public or authorized content is supported."
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "📌 How to use NEXORA:\n\n"
        "1. Copy an Instagram Reel link.\n"
        "2. Send the link here.\n"
        "3. Wait for the video.\n\n"
        "Maximum video size: 45 MB."
    )


@dp.message()
async def handle_link(message: Message):
    url = (message.text or "").strip()

    if not valid_instagram_url(url):
        await message.answer(
            "❌ Please send a valid public Instagram Reel link.\n\n"
            "Example:\n"
            "https://www.instagram.com/reel/..."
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
            download_reel, url, folder
        )

        await status.edit_text(
            "📤 Download complete! Sending video..."
        )

        video = FSInputFile(filepath)

        await message.answer_video(
            video=video,
            caption=f"✅ Downloaded by NEXORA AI\n\n{title[:500]}"
        )

        await status.delete()

    except ValueError as error:
        if str(error) == "VIDEO_TOO_LARGE":
            await status.edit_text(
                "⚠️ This video is larger than 45 MB.\n"
                "Please try a smaller video."
            )
        else:
            await status.edit_text(
                "❌ Could not download this video."
            )

    except Exception as error:
        logging.exception("Download error: %s", error)

        await status.edit_text(
            "❌ Download failed.\n\n"
            "The video may be private, unavailable, "
            "or blocked by Instagram.\n"
            "Please try another public Reel."
        )

    finally:
        shutil.rmtree(folder, ignore_errors=True)


async def main():
    logging.info("NEXORA Reels Downloader is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
