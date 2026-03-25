from elasticsearch import Elasticsearch
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX
from app.ingest.embedder import embed_text

def main():
    es = Elasticsearch(ELASTICSEARCH_URL)

    query = input("Nhập câu hỏi: ").strip()
    query_vector = embed_text(query)

    response = es.search(
        index=ELASTICSEARCH_INDEX,
        knn={
            "field": "embedding",
            "query_vector": query_vector,
            "k": 5,
            "num_candidates": 20
        }
    )

    hits = response["hits"]["hits"]

    print("\nKết quả tìm kiếm:")
    for i, hit in enumerate(hits, start=1):
        source = hit["_source"]
        print(f"\n--- Kết quả {i} ---")
        print("ID:", source.get("id"))
        print("Type:", source.get("type"))
        print("Title:", source.get("title"))
        print("Content:", source.get("content"))


if __name__ == "__main__":
    main()