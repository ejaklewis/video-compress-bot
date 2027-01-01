import os
import asyncio
import subprocess
import uuid
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hantar video, aku compress kan untuk kau.")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("Downloading...")
    try:
        video = update.message.video or update.message.document
        file = await video.get_file()
        uid = str(uuid.uuid4())[:8]
        inp = f"/tmp/in_{uid}.mp4"
        out = f"/tmp/out_{uid}.mp4"
        await file.download_to_drive(inp)
        await msg.edit_text("Compressing...")

        cmd = ["ffmpeg", "-y", "-i", inp, "-vcodec", "libx264", "-crf", "23", "-preset", "fast", "-vf", "scale=-2:1080", "-acodec", "aac", out]
        
      result = subprocess.run(cmd, capture_output=True)
        if result.returncode != 0:
            await msg.edit_text("Gagal compress. Cuba video lain.")
            return

        await msg.edit_text("Uploading...")
        with open(out, "rb") as f:
            await update.message.reply_document(document=f, caption="Siap! 1080p ✅")
        await msg.delete()
