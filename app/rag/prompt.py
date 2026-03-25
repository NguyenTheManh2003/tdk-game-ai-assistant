def build_prompt(question: str, contexts: list[dict]) -> str:
    if not contexts:
        context_text = "Không có dữ liệu liên quan."
    else:
        context_text = "\n\n".join(
            f"[{ctx.get('type', 'unknown')}] {ctx.get('title', '')}\n{ctx.get('content', '')}"
            for ctx in contexts
        )

    return f"""
Bạn là trợ lý hỗ trợ game.
Chỉ trả lời dựa trên dữ liệu được cung cấp.
Không được tự bịa thêm thông tin ngoài dữ liệu.
Nếu không tìm thấy dữ liệu phù hợp, hãy trả lời:
"Hiện chưa có dữ liệu rõ ràng về nội dung này trong kho game."

Dữ liệu:
{context_text}

Câu hỏi người chơi:
{question}
"""