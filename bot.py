import os
import subprocess
import tempfile
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("Downloading...")
    try:
        # Ambil file - video atau document
        if update.message.video:
            file = await update.message.video.get_file()
        elif update.message.document:
            file = await update.message.document.get_file()
        else:
            await msg.edit_text("Hantar video je.")
            return

        with tempfile.TemporaryDirectory() as tmp:
            inp = os.path.join(tmp, "in.mp4")
            out = os.path.join(tmp, "out.mp4")

            await file.download_to_drive(inp)
            await msg.edit_text("Compressing ke 1080p...")

            cmd = [
                "ffmpeg", "-y", "-i", inp,
                "-vcodec", "libx264",
                "-crf", "23",
                "-preset", "fast",
                "-vf", "scale=-2:1080",
                "-acodec", "aac",
                out
            ]
            result = subprocess.run(cmd, capture_output=True)

            if result.returncode != 0:
                await msg.edit_text("Gagal compress. Cuba video lain.")
                return

            await msg.edit_text("Uploading...")
            with open(out, "rb") as f:
                await update.message.reply_document(document=f, caption="Siap! 1080p ✅")
            await msg.delete()

    except Exception as e:
        print("ERROR:", e)
        try:
            await msg.edit_text("Gagal. Cuba video pendek sikit / hantar sebagai Video, bukan File.")
        except:
            pass

def main():
    app = ApplicationBuilder().token(TOKEN).read_timeout(300).write_timeout(300).connect_timeout(60).pool_timeout(300).build()
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_video))
    print("Bot jalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
