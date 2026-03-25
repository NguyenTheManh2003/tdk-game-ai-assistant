from elasticsearch import Elasticsearch
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX, TOP_K
from app.ingest.embedder import embed_text

es = Elasticsearch(ELASTICSEARCH_URL)


def retrieve_documents(query: str, top_k: int = TOP_K):
    query_vector = embed_text(query)

    response = es.search(
        index=ELASTICSEARCH_INDEX,
        size=top_k,
        knn={
            "field": "embedding",
            "query_vector": query_vector,
            "k": max(top_k, 10),
            "num_candidates": 50
        },
        query={
            "bool": {
                "should": [
                    {"match": {"content": {"query": query, "boost": 2}}},
                    {"match": {"title": {"query": query, "boost": 3}}}
                ]
            }
        }
    )

    return response["hits"]["hits"]