from telegram.ext import Application, CommandHandler, MessageHandler, filters
from app.bot.handlers import handle_user_message
from app.config.settings import TELEGRAM_BOT_TOKEN


async def start_command(update, context):
    await update.message.reply_text(
        "Hằng Nga xin chào Thượng Tiên ✨\n"
        "Nếu ở trong nhóm, Thượng Tiên hãy tag Hằng Nga để hỏi nhé."
    )


def run_bot():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_message))

    print("🤖 Bot đang chạy...")
    app.run_polling()