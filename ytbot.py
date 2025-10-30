import os
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "7667103861:AAEQSEzc8BIkSG7zQ0USDFJE6M_Yul6hLY4"

SAVE_PATH = "downloads"
os.makedirs(SAVE_PATH, exist_ok=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Kirim link YouTube ke saya untuk diunduh (max 720p).")

async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    await update.message.reply_text("Sedang mengunduh... tunggu sebentar.")

    ydl_opts = {
        "outtmpl": os.path.join(SAVE_PATH, "%(title)s.%(ext)s"),
        "format": "best[height<=720]",
        "noplaylist": True,
        "quiet": True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        # pastikan file path benar
        full_path = os.path.abspath(filename)

        # cek apakah file benar-benar ada
        if not os.path.exists(full_path):
            await update.message.reply_text("Gagal menemukan file video setelah diunduh.")
            return

        # cek ukuran file
        file_size = os.path.getsize(full_path)
        if file_size > 2 * 1024 * 1024 * 1024:
            await update.message.reply_text("❌ File terlalu besar (lebih dari 2GB), tidak bisa dikirim via Telegram.")
            return

        # kirim video
        with open(full_path, "rb") as video:
            await update.message.reply_video(video)

        await update.message.reply_text("✅ Unduhan selesai dan berhasil dikirim.")

    except Exception as e:
        await update.message.reply_text(f"Gagal mengunduh: {str(e)}")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download))

print("Bot berjalan...")
app.run_polling()
