import json
import argparse
from elasticsearch import Elasticsearch, helpers
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX

INPUT_FILE = "data/processed/embeddings.jsonl"
BATCH_SIZE = 200


def load_embeddings(path):
    docs = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                docs.append(json.loads(line))
    return docs


def chunk_list(data, batch_size):
    for i in range(0, len(data), batch_size):
        yield data[i:i + batch_size]


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--index",
        dest="target_index",
        default=None,
        help="Tên index thật muốn ghi vào. Nếu không truyền sẽ dùng ELASTICSEARCH_INDEX."
    )
    return parser.parse_args()


def main():
    args = parse_args()
    target_index = args.target_index or ELASTICSEARCH_INDEX

    es = Elasticsearch(ELASTICSEARCH_URL)

    docs = load_embeddings(INPUT_FILE)
    total = len(docs)

    if total == 0:
        print("Không có embeddings nào để index.")
        return

    print(f"Tổng số documents cần index: {total}")
    print(f"Đang index vào: {target_index}")

    indexed = 0

    for batch_index, batch_docs in enumerate(chunk_list(docs, BATCH_SIZE), start=1):
        actions = []
        for doc in batch_docs:
            actions.append({
                "_op_type": "index",
                "_index": target_index,
                "_id": doc["id"],
                "_source": doc
            })

        helpers.bulk(es, actions)
        indexed += len(batch_docs)

        print(
            f"[Batch {batch_index}] Indexed {len(batch_docs)} docs "
            f"({indexed}/{total})"
        )

    res = es.count(index=target_index)
    print(f"Đã index xong. Tổng documents hiện có trong {target_index}: {res['count']}")


if __name__ == "__main__":
    main()