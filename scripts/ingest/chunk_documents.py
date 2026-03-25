import json

INPUT_FILE = "data/processed/documents.json"
OUTPUT_FILE = "data/processed/chunked_documents.json"

CHUNK_SIZE = 500


def chunk_text(text: str, chunk_size: int):
    text = text.strip()
    if not text:
        return []

    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        documents = json.load(f)

    chunked_docs = []

    for doc in documents:
        chunks = chunk_text(doc.get("content", ""), CHUNK_SIZE)

        if not chunks:
            continue

        for idx, chunk in enumerate(chunks, start=1):
            chunked_docs.append({
                "id": f"{doc['id']}_chunk_{idx}",
                "parent_id": doc["id"],
                "source": doc.get("source"),
                "source_file": doc.get("source_file"),
                "title": doc.get("title"),
                "content": chunk,
                "type": doc.get("type"),
                "metadata": doc.get("metadata", {})
            })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(chunked_docs, f, ensure_ascii=False, indent=2)

    print(f"Đã lưu {len(chunked_docs)} chunks vào {OUTPUT_FILE}")


if __name__ == "__main__":
    main()