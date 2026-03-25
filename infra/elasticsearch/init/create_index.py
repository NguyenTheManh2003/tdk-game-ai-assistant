from elasticsearch import Elasticsearch
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX

EMBEDDING_DIMS = 3072


def main():
    es = Elasticsearch(ELASTICSEARCH_URL)

    if es.indices.exists(index=ELASTICSEARCH_INDEX):
        print(f"Index {ELASTICSEARCH_INDEX} đã tồn tại.")
        return

    mapping = {
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "parent_id": {"type": "keyword"},
                "type": {"type": "keyword"},
                "title": {
                    "type": "text",
                    "fields": {
                        "keyword": {"type": "keyword", "ignore_above": 256}
                    }
                },
                "content": {"type": "text"},
                "metadata": {"type": "object", "enabled": True},
                "embedding": {
                    "type": "dense_vector",
                    "dims": EMBEDDING_DIMS,
                    "index": True,
                    "similarity": "cosine"
                }
            }
        }
    }

    es.indices.create(index=ELASTICSEARCH_INDEX, body=mapping)
    print(f"Đã tạo index {ELASTICSEARCH_INDEX}")


if __name__ == "__main__":
    main()