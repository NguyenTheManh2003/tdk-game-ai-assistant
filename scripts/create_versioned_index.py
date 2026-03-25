from elasticsearch import Elasticsearch
from datetime import datetime
from app.config.settings import ELASTICSEARCH_URL

EMBEDDING_DIMS = 3072
INDEX_PREFIX = "game_knowledge"


def generate_index_name():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{INDEX_PREFIX}_{timestamp}"


def main():
    es = Elasticsearch(ELASTICSEARCH_URL)
    index_name = generate_index_name()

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

    es.indices.create(index=index_name, body=mapping)

    print(f"Da tao index moi: {index_name}")
    print(index_name)


if __name__ == "__main__":
    main()