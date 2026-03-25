import json
import os
import hashlib
from app.ingest.embedder import embed_texts


def make_content_hash(doc):
    raw = json.dumps(
        {
            "title": doc.get("title", ""),
            "content": doc.get("content", ""),
            "type": doc.get("type", ""),
            "metadata": doc.get("metadata", {}),
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def load_existing_embeddings(path):
    existing = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    existing[row["id"]] = row
    return existing


def chunk_list(data, batch_size):
    for i in range(0, len(data), batch_size):
        yield data[i:i + batch_size]


def run_embedding_pipeline(input_file, output_file, batch_size=50):
    with open(input_file, "r", encoding="utf-8") as fin:
        docs = json.load(fin)

    existing_embeddings = load_existing_embeddings(output_file)

    docs_to_process = []
    new_embeddings_map = {}

    for doc in docs:
        doc_id = doc["id"]
        current_hash = make_content_hash(doc)
        old_row = existing_embeddings.get(doc_id)
        old_hash = old_row.get("content_hash") if old_row else None

        if old_hash == current_hash:
            new_embeddings_map[doc_id] = old_row
        else:
            doc["content_hash"] = current_hash
            docs_to_process.append(doc)

    total = len(docs_to_process)

    if total == 0:
        print("Không có document mới hoặc thay đổi cần embedding.")
    else:
        print(f"Tổng số documents cần embedding/update: {total}")

        processed = 0
        for batch_index, batch_docs in enumerate(chunk_list(docs_to_process, batch_size), start=1):
            texts = [doc.get("content", "") for doc in batch_docs]
            embeddings = embed_texts(texts)

            for doc, embedding in zip(batch_docs, embeddings):
                new_embeddings_map[doc["id"]] = {
                    "id": doc["id"],
                    "parent_id": doc.get("parent_id"),
                    "source": doc.get("source"),
                    "source_file": doc.get("source_file"),
                    "type": doc.get("type"),
                    "title": doc.get("title"),
                    "content": doc.get("content"),
                    "metadata": doc.get("metadata", {}),
                    "content_hash": doc["content_hash"],
                    "embedding": embedding,
                }

            processed += len(batch_docs)
            print(f"[Batch {batch_index}] {processed}/{total}")

    current_ids = {doc["id"] for doc in docs}
    final_rows = [
        row for doc_id, row in new_embeddings_map.items()
        if doc_id in current_ids and row is not None
    ]

    with open(output_file, "w", encoding="utf-8") as fout:
        for row in final_rows:
            fout.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Đã ghi lại {len(final_rows)} embeddings vào {output_file}.")