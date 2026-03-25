import json
from elasticsearch import Elasticsearch, helpers
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX

INPUT_FILE = "data/processed/embeddings.jsonl"
BATCH_SIZE = 200


def load_local_docs(path):
    docs = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                docs[row["id"]] = row
    return docs


def get_es_ids(es, index_name, scroll_size=500):
    es_ids = set()

    response = es.search(
        index=index_name,
        scroll="2m",
        size=scroll_size,
        _source=False,
        query={"match_all": {}}
    )

    scroll_id = response["_scroll_id"]
    hits = response["hits"]["hits"]

    while hits:
        for hit in hits:
            es_ids.add(hit["_id"])

        response = es.scroll(scroll_id=scroll_id, scroll="2m")
        scroll_id = response["_scroll_id"]
        hits = response["hits"]["hits"]

    try:
        es.clear_scroll(scroll_id=scroll_id)
    except Exception:
        pass

    return es_ids


def chunk_list(data, batch_size):
    for i in range(0, len(data), batch_size):
        yield data[i:i + batch_size]


def main():
    es = Elasticsearch(ELASTICSEARCH_URL)

    local_docs = load_local_docs(INPUT_FILE)
    local_ids = set(local_docs.keys())
    es_ids = get_es_ids(es, ELASTICSEARCH_INDEX)

    missing_ids = list(local_ids - es_ids)

    if not missing_ids:
        print("Không có document nào bị thiếu trong ES.")
        return

    print(f"Có {len(missing_ids)} document bị thiếu. Bắt đầu re-index...")

    missing_docs = [local_docs[doc_id] for doc_id in missing_ids]

    indexed = 0
    for batch_index, batch_docs in enumerate(chunk_list(missing_docs, BATCH_SIZE), start=1):
        actions = []
        for doc in batch_docs:
            actions.append({
                "_op_type": "index",
                "_index": ELASTICSEARCH_INDEX,
                "_id": doc["id"],
                "_source": doc
            })

        helpers.bulk(es, actions)
        indexed += len(batch_docs)

        print(
            f"[Batch {batch_index}] Re-indexed {len(batch_docs)} docs "
            f"({indexed}/{len(missing_docs)})"
        )

    print("Re-index phần thiếu hoàn tất.")


if __name__ == "__main__":
    main()