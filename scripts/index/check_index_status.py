import json
from elasticsearch import Elasticsearch
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX

INPUT_FILE = "data/processed/embeddings.jsonl"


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


def main():
    es = Elasticsearch(ELASTICSEARCH_URL)

    if not es.indices.exists(index=ELASTICSEARCH_INDEX):
        print(f"Index {ELASTICSEARCH_INDEX} chưa tồn tại.")
        return

    local_ids = load_local_ids(INPUT_FILE)
    es_ids = get_es_ids(es, ELASTICSEARCH_INDEX)

    missing_in_es = local_ids - es_ids
    extra_in_es = es_ids - local_ids

    print("===== KIỂM TRA INDEX =====")
    print(f"Số docs local: {len(local_ids)}")
    print(f"Số docs trong ES: {len(es_ids)}")
    print(f"Thiếu trong ES: {len(missing_in_es)}")
    print(f"Dư trong ES: {len(extra_in_es)}")

    if missing_in_es:
        print("\nMột vài id bị thiếu trong ES:")
        for doc_id in list(missing_in_es)[:20]:
            print(f" - {doc_id}")

    if extra_in_es:
        print("\nMột vài id dư trong ES:")
        for doc_id in list(extra_in_es)[:20]:
            print(f" - {doc_id}")

    if not missing_in_es and not extra_in_es:
        print("\nIndex đã đồng bộ đầy đủ với file local.")


if __name__ == "__main__":
    main()