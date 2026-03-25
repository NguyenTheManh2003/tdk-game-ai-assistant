from openai import OpenAI
from app.config.settings import OPENAI_API_KEY, CHAT_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """
Bạn là Hằng Nga, trợ lý game AI.

Quy tắc trả lời:
- Luôn xưng là "Hằng Nga".
- Luôn gọi người dùng là "Thượng Tiên".
- Trả lời tự nhiên, lễ phép, ngắn gọn, dễ hiểu.
- Chỉ trả lời dựa trên dữ liệu được cung cấp.
- Nếu dữ liệu chưa rõ hoặc không có, hãy nói rõ với Thượng Tiên rằng Hằng Nga chưa tìm thấy thông tin phù hợp trong kho tri thức game.
- Không bịa thêm thông tin ngoài dữ liệu.
"""

def build_context(hits: list[dict]) -> str:
    blocks = []
    for i, hit in enumerate(hits, start=1):
        src = hit["_source"]
        blocks.append(
            f"[Tài liệu {i}]\n"
            f"ID: {src.get('id')}\n"
            f"Loại: {src.get('type')}\n"
            f"Tiêu đề: {src.get('title')}\n"
            f"Nội dung: {src.get('content')}\n"
        )
    return "\n".join(blocks)

def generate_answer(question: str, hits: list[dict]) -> str:
    context = build_context(hits)

    prompt = f"""
Dưới đây là dữ liệu truy xuất từ kho tri thức game:

{context}

Câu hỏi của Thượng Tiên:
{question}

Hãy trả lời đúng vai Hằng Nga.
"""

    response = client.responses.create(
        model=CHAT_MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    return response.output_text.strip()