import xml.etree.ElementTree as ET
from typing import List, Dict
from app.ingest.loaders.base_loader import BaseLoader


class XMLLoader(BaseLoader):
    def load(self, path: str) -> List[Dict]:
        tree = ET.parse(path)
        root = tree.getroot()

        items = {}

        for node in root.findall("text"):
            text_id = node.attrib.get("id", "")
            value = node.attrib.get("value", "").strip()

            # Ví dụ id: t_tpl_52455_4
            parts = text_id.split("_")
            if len(parts) < 4:
                continue

            item_id = parts[2]
            field = parts[3]

            doc_id = f"item_{item_id}"

            if doc_id not in items:
                items[doc_id] = {
                    "id": doc_id,
                    "source": "xml",
                    "source_file": path,
                    "title": "",
                    "content": "",
                    "type": "item",
                    "metadata": {
                        "item_id": item_id
                    }
                }

            # Bạn có thể chỉnh mapping field theo data game của bạn
            if field == "1":
                items[doc_id]["title"] = value
            else:
                if value and value != "0":
                    if items[doc_id]["content"]:
                        items[doc_id]["content"] += "\n"
                    items[doc_id]["content"] += value

        documents = []
        for doc in items.values():
            # Nếu content rỗng thì lấy title làm content tối thiểu
            if not doc["content"]:
                doc["content"] = doc["title"]
            documents.append(doc)

        return documents