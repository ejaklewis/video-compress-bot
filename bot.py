import os
import subprocess
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("BOT_TOKEN")

def compress_video(input_path, output_path):
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30",
        "-c:v", "libx264",
        "-preset", "medium",
        "-b:v", "4M",
        "-maxrate", "5M",
        "-bufsize", "10M",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path
    ]
    subprocess.run(cmd, check=True)
    return output_path

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    await msg.reply_text("Tengah compress... 1080x1920, 4-5 Mbps, tunggu sikit ⏳")

    # Ambil file - Document (File) diutamakan, sebab tak kena compress Telegram
    file_obj = None
    file_name = "input.mp4"
    if msg.document:
        file_obj = await msg.document.get_file()
        file_name = msg.document.file_name or "input.mp4"
    elif msg.video:
        file_obj = await msg.video.get_file()

    if not file_obj:
        await msg.reply_text("Hantar sebagai Video atau File ya")
        return

    input_path = f"/tmp/{msg.message_id}_{file_name}"
    output_path = f"/tmp/{msg.message_id}_compressed.mp4"

    await file_obj.download_to_drive(input_path)

    try:
        compress_video(input_path, output_path)
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        await msg.reply_document(
            document=open(output_path, "rb"),
            filename="compressed_1080p.mp4",
            caption=f"Siap! 1080x1920 | 4Mbps | {size_mb:.1f} MB ✅\nDownload file ni, jangan forward, terus upload Status."
        )
    except Exception as e:
        await msg.reply_text(f"Error: {e}")
    finally:
        for p in [input_path, output_path]:
            if os.path.exists(p):
                os.remove(p)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_video))
    app.run_polling()

if __name__ == "__main__":
    main()
