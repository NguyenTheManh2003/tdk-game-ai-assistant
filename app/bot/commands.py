async def start_command(update, context):
    await update.message.reply_text(
        "Xin chào, ta là trợ lý game. Bạn có thể hỏi về vật phẩm, nhiệm vụ, NPC hoặc nội dung game."
    )


async def help_command(update, context):
    await update.message.reply_text(
        "Ví dụ câu hỏi:\n"
        "- Linh Thạch kiếm ở đâu?\n"
        "- Đường Tăng ở map nào?\n"
        "- Quest này làm sao tiếp?\n"
        "- Thanh Túc Điền dùng để làm gì?"
    )