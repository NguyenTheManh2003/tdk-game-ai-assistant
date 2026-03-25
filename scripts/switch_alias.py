import argparse
from elasticsearch import Elasticsearch
from app.config.settings import ELASTICSEARCH_URL, ELASTICSEARCH_INDEX

# ELASTICSEARCH_INDEX trong settings.py nên là alias
# ví dụ: game_knowledge_alias


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", required=True, help="Tên index mới để alias trỏ tới")
    return parser.parse_args()


def main():
    args = parse_args()
    new_index = args.index
    alias_name = ELASTICSEARCH_INDEX

    es = Elasticsearch(ELASTICSEARCH_URL)

    actions = []

    if es.indices.exists_alias(name=alias_name):
        old_indices = es.indices.get_alias(name=alias_name).keys()
        for old_index in old_indices:
            actions.append({
                "remove": {
                    "index": old_index,
                    "alias": alias_name
                }
            })

    actions.append({
        "add": {
            "index": new_index,
            "alias": alias_name
        }
    })

    es.indices.update_aliases(body={"actions": actions})
    print(f"Alias {alias_name} da tro sang {new_index}")


if __name__ == "__main__":
    main()