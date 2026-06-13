import telebot
from telebot import types
import yt_dlp
import os

BOT_TOKEN = "7325333749:AAGuciHvW6E0NJg4vlSk4L7jBi2la-oD37A"

bot = telebot.TeleBot(BOT_TOKEN)

user_links = {}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "👋 Send me a YouTube link."
    )

@bot.message_handler(func=lambda m: m.text and ("youtube.com" in m.text or "youtu.be" in m.text))
def get_video(message):
    try:
        url = message.text.strip()
        user_links[message.chat.id] = url

        with yt_dlp.YoutubeDL({}) as ydl:
            info = ydl.extract_info(url, download=False)

        title = info.get("title", "Unknown")

        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton("360p", callback_data="360"),
            types.InlineKeyboardButton("720p", callback_data="720")
        )
        markup.row(
            types.InlineKeyboardButton("Audio", callback_data="audio")
        )

        bot.send_message(
            message.chat.id,
            f"🎬 {title}\n\nChoose quality:",
            reply_markup=markup
        )

    except Exception as e:
        bot.reply_to(message, f"❌ Error:\n{e}")

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    chat_id = call.message.chat.id

    if chat_id not in user_links:
        bot.answer_callback_query(call.id, "Send a link first.")
        return

    url = user_links[chat_id]

    try:
        bot.edit_message_text(
            "⏳ Downloading...",
            chat_id,
            call.message.message_id
        )

        if call.data == "360":
            fmt = "18"
            ext = "mp4"

        elif call.data == "720":
            fmt = "22"
            ext = "mp4"

        elif call.data == "audio":
            fmt = "bestaudio"
            ext = "mp3"

        else:
            bot.answer_callback_query(call.id, "Invalid option")
            return

        ydl_opts = {
            "format": fmt,
            "outtmpl": "download.%(ext)s"
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

        file_path = f"download.{ext}"

        if call.data == "audio":
            with open(file_path, "rb") as audio:
                bot.send_audio(
                    chat_id,
                    audio,
                    title=info.get("title", "Audio")
                )
        else:
            with open(file_path, "rb") as video:
                bot.send_video(
                    chat_id,
                    video,
                    caption=info.get("title", "Video")
                )

        os.remove(file_path)

    except Exception as e:
        bot.send_message(chat_id, f"❌ Error:\n{e}")

print("Bot Running...")
bot.infinity_polling()