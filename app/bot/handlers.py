import json
from datetime import datetime
from pathlib import Path

from telegram.constants import ChatType
from app.rag.retriever import retrieve_documents
from app.rag.answer import generate_answer


def append_telegram_log(user_id, username, chat_id, message, response, context_count):
    log_path = Path("logs/telegram_updates.jsonl")
    log_path.parent.mkdir(parents=True, exist_ok=True)

    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": str(user_id),
        "username": username or "",
        "chat_id": str(chat_id),
        "message": message,
        "response": response,
        "context_count": context_count,
        "source": "telegram",
    }

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def should_reply_to_message(update, context) -> bool:
    message = update.message
    if not message or not message.text:
        return False

    chat_type = message.chat.type

    # Chat riêng: luôn trả lời
    if chat_type == ChatType.PRIVATE:
        return True

    # Group / supergroup: chỉ trả lời khi bị tag hoặc reply vào bot
    bot_username = context.bot.username.lower()
    text_lower = message.text.lower()

    # 1) Có tag @botusername
    if f"@{bot_username}" in text_lower:
        return True

    # 2) Reply vào tin nhắn của bot
    if (
        message.reply_to_message
        and message.reply_to_message.from_user
        and message.reply_to_message.from_user.id == context.bot.id
    ):
        return True

    return False


async def handle_user_message(update, context):
    message = update.message
    if not message or not message.text:
        return

    if not should_reply_to_message(update, context):
        return

    user_text = message.text.strip()

    # Nếu ở group mà có tag bot, bỏ tag ra cho sạch câu hỏi
    bot_username = context.bot.username
    user_text = user_text.replace(f"@{bot_username}", "").strip()

    if not user_text:
        await message.reply_text("Bạn hãy nhập câu hỏi sau khi tag mình nhé.")
        return

    try:
        docs = retrieve_documents(user_text)
        answer = generate_answer(user_text, docs)
        await message.reply_text(answer)

        append_telegram_log(
            user_id=message.from_user.id if message.from_user else "",
            username=message.from_user.username if message.from_user else "",
            chat_id=message.chat.id if message.chat else "",
            message=user_text,
            response=answer,
            context_count=len(docs) if docs else 0,
        )

    except Exception as e:
        error_msg = f"Hiện tại đang gặp chút trục trặc khi tra cứu dữ liệu. Hãy thử lại sau."
        print(f"[handle_user_message] Lỗi: {e}")
        await message.reply_text(error_msg)

        append_telegram_log(
            user_id=message.from_user.id if message.from_user else "",
            username=message.from_user.username if message.from_user else "",
            chat_id=message.chat.id if message.chat else "",
            message=user_text,
            response=f"ERROR: {str(e)}",
            context_count=0,
        )