# Telegram bot entry point

from telegram.ext import MessageHandler, filters, ApplicationBuilder
from dotenv import load_dotenv
import os

from telegrambot.handlers import (
    error_handler,
    handle_message_text)
from telegrambot.handle_voice import handle_message_voice
from telegrambot.handle_photo import handle_message_photo

load_dotenv()  # Load environment variables from .env file

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

def main():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message_text))
    app.add_handler(MessageHandler(filters.VOICE, handle_message_voice))
    app.add_handler(MessageHandler(filters.PHOTO, handle_message_photo))  # <-- Add this

    app.add_error_handler(error_handler)

    app.run_polling()


if __name__ == "__main__":
    main()