import os
import subprocess
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import imageio_ffmpeg

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ["BOT_TOKEN"]
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hantar video, saya akan compress jadi kecik.")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    await msg.reply_text("Compressing... tunggu sikit.")
    file = await msg.video.get_file()
    inp = "in.mp4"
    out = "out.mp4"
    await file.download_to_drive(inp)
    cmd = [FFMPEG, "-y", "-i", inp, "-vcodec", "libx264", "-crf", "28", "-preset", "fast", "-vf", "scale=1280:-2", "-acodec", "aac", out]
    subprocess.run(cmd, capture_output=True)
    if os.path.exists(out):
        await msg.reply_video(video=open(out, "rb"), caption="Siap! Dah compress.")
    else:
        await msg.reply_text("Fail compress video tu.")
    for f in [inp, out]:
        if os.path.exists(f):
            os.remove(f)

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.VIDEO, handle_video))
app.run_polling()
