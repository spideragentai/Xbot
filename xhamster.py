import telebot
import yt_dlp
import os
import tempfile
from telebot import types

# توکن ربات رو از BotFather بگیر و اینجا بذار
TOKEN = "9261161128:AAHg_FNn5EzDQMKOpKDp3FskwnGnNo904Gw"

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, 
        "سلام!\n"
        "لینک ویدیوی xHamster رو بفرست تا برات دانلود کنم.\n\n"
        "مثال:\n"
        "https://xhamster.com/videos/....")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    url = message.text.strip()

    if "xhamster" not in url.lower():
        bot.reply_to(message, "لطفاً فقط لینک معتبر xHamster بفرست.")
        return

    msg = bot.reply_to(message, "⏳ در حال دانلود... لطفاً صبر کن")

    try:
        # پوشه موقت برای دانلود
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts = {
                'format': 'best[height<=720]/best',  # حداکثر ۷۲۰p برای حجم کمتر
                'outtmpl': os.path.join(tmpdir, '%(title).100s.%(ext)s'),
                'quiet': True,
                'no_warnings': True,
                'merge_output_format': 'mp4',
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

                # اگر فایل mp4 نبود، پسوند رو درست کن
                if not filename.endswith('.mp4'):
                    filename = os.path.splitext(filename)[0] + '.mp4'

            # بررسی وجود فایل
            if not os.path.exists(filename):
                # بعضی وقت‌ها اسم فایل کمی فرق می‌کنه
                files = os.listdir(tmpdir)
                if files:
                    filename = os.path.join(tmpdir, files[0])
                else:
                    raise Exception("فایل دانلود نشد")

            file_size = os.path.getsize(filename) / (1024 * 1024)  # به مگابایت

            if file_size > 49:  # محدودیت تقریبی تلگرام
                bot.edit_message_text(
                    f"حجم فایل حدود {file_size:.1f} مگابایته و از حد مجاز تلگرام بیشتره.\n"
                    "نمی‌تونم بفرستم.",
                    chat_id=message.chat.id,
                    message_id=msg.message_id
                )
                return

            # ارسال ویدیو
            with open(filename, 'rb') as video:
                bot.send_video(
                    message.chat.id,
                    video,
                    caption=f"✅ دانلود شد\n{info.get('title', '')[:100]}",
                    reply_to_message_id=message.message_id,
                    supports_streaming=True
                )

            bot.delete_message(message.chat.id, msg.message_id)

    except Exception as e:
        bot.edit_message_text(
            f"❌ خطا در دانلود:\n`{str(e)[:300]}`",
            chat_id=message.chat.id,
            message_id=msg.message_id,
            parse_mode="Markdown"
        )

print("ربات روشن شد...")
bot.infinity_polling()