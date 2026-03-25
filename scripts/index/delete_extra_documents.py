import json
from elasticsearch import Elasticsearch, helpers
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX

INPUT_FILE = "data/processed/embeddings.jsonl"
BATCH_SIZE = 200


def load_local_ids(path):
    ids = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                ids.add(row["id"])
    return ids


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

    local_ids = load_local_ids(INPUT_FILE)
    es_ids = get_es_ids(es, ELASTICSEARCH_INDEX)

    extra_ids = list(es_ids - local_ids)

    if not extra_ids:
        print("Không có document dư nào trong ES.")
        return

    print(f"Có {len(extra_ids)} document dư trong ES. Bắt đầu xóa...")

    deleted = 0
    for batch_index, batch_ids in enumerate(chunk_list(extra_ids, BATCH_SIZE), start=1):
        actions = []
        for doc_id in batch_ids:
            actions.append({
                "_op_type": "delete",
                "_index": ELASTICSEARCH_INDEX,
                "_id": doc_id
            })

        helpers.bulk(es, actions, raise_on_error=False)
        deleted += len(batch_ids)

        print(
            f"[Batch {batch_index}] Deleted {len(batch_ids)} docs "
            f"({deleted}/{len(extra_ids)})"
        )

    print("Xóa document dư hoàn tất.")


if __name__ == "__main__":
    main()