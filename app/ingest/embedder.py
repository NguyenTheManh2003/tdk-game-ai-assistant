import time
from openai import OpenAI
from app.config.settings import OPENAI_API_KEY, EMBED_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)


def clean_text(text: str) -> str:
    return " ".join((text or "").replace("\n", " ").split()).strip()


def embed_text(text: str, max_retries: int = 5) -> list[float]:
    embeddings = embed_texts([text], max_retries=max_retries)
    return embeddings[0] if embeddings else []


def embed_texts(texts: list[str], max_retries: int = 5) -> list[list[float]]:
    cleaned_texts = [clean_text(text) for text in texts]
    cleaned_texts = [text for text in cleaned_texts if text]

    if not cleaned_texts:
        return []

    last_error = None

    for attempt in range(max_retries):
        try:
            response = client.embeddings.create(
                model=EMBED_MODEL,
                input=cleaned_texts
            )
            return [item.embedding for item in response.data]

        except Exception as e:
            last_error = e
            wait_time = min(2 ** attempt, 20)
            print(f"[embed_texts] Lỗi lần {attempt + 1}/{max_retries}: {e}")
            print(f"[embed_texts] Nghỉ {wait_time}s rồi thử lại...")
            time.sleep(wait_time)

    raise RuntimeError(f"Không thể tạo embeddings sau {max_retries} lần thử: {last_error}")