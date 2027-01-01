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

        cmd = ["ffmpeg", "-y", "-i", inp, "-vcodec", "libx264", "-crf", "28", "-preset", "fast", "-vf", "scale=-2:720", "-acodec", "aac", out]
        proc = await asyncio.to_thread(subprocess.run, cmd, capture_output=True)
        if not os.path.exists(out):
            await msg.edit_text("Gagal compress. Cuba video lain.")
            return

        await msg.edit_text("Uploading...")
        with open(out, "rb") as f:
            await update.message.reply_video(video=f, caption="Siap! ✅")
        await msg.delete()
    except Exception as e:
        await msg.edit_text(f"Error: {e}")
    finally:
        for p in [f"/tmp/in_{uid}.mp4", f"/tmp/out_{uid}.mp4"]:
            if os.path.exists(p):
                os.remove(p)

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_video))
    app.run_polling()

if __name__ == "__main__":
    main()
