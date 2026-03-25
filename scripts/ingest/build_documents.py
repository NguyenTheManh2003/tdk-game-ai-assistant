import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RAW_DIR = Path("data/raw")
OUTPUT_FILE = Path("data/processed/documents.json")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)


def load_json(filename: str):
    path = RAW_DIR / filename
    if not path.exists():
        print(f"Không tìm thấy file: {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_xml_item_documents(filename: str):
    path = RAW_DIR / filename
    if not path.exists():
        print(f"Không tìm thấy file XML: {path}")
        return []

    tree = ET.parse(path)
    root = tree.getroot()

    grouped = {}

    for node in root.iter("text"):
        text_id = node.attrib.get("id", "").strip()
        value = node.attrib.get("value", "").strip()

        match = re.match(r"t_tpl_(\d+)_(\d+)", text_id)
        if not match:
            continue

        item_id, field_no = match.groups()
        grouped.setdefault(item_id, {})
        grouped[item_id][field_no] = value

    documents = []

    for item_id, fields in grouped.items():
        title = fields.get("1", "").strip()
        description = fields.get("2", "").strip()
        category = fields.get("3", "").strip()

        if not title:
            continue

        content_parts = [f"Tên vật phẩm: {title}"]
        if description:
            content_parts.append(f"Mô tả: {description}")
        if category:
            content_parts.append(f"Loại: {category}")

        documents.append({
            "id": f"xml_item_{item_id}",
            "type": "item",
            "title": title,
            "content": ". ".join(content_parts) + ".",
            "metadata": {
                "item_id": item_id,
                "category": category,
                "source_file": filename,
            }
        })

    print(f"Đọc XML {filename}: {len(documents)} item documents")
    return documents


def build_item_documents(items):
    documents = []
    for item in items:
        item_id = item.get("id")
        name = item.get("name", "").strip()
        description = item.get("description", "").strip()
        source = item.get("source", "").strip()

        if not name:
            continue

        content_parts = [f"Tên vật phẩm: {name}"]
        if description:
            content_parts.append(f"Mô tả: {description}")
        if source:
            content_parts.append(f"Nguồn hoặc liên quan: {source}")

        documents.append({
            "id": f"item_{item_id}",
            "type": "item",
            "title": name,
            "content": ". ".join(content_parts) + ".",
            "metadata": {
                "item_id": item_id,
                "source_file": "items.json"
            }
        })
    return documents


def build_npc_documents(npcs):
    documents = []
    for npc in npcs:
        npc_id = npc.get("id")
        name = npc.get("name", "").strip()
        map_name = npc.get("map", "").strip()
        role = npc.get("role", "").strip()

        if not name:
            continue

        content_parts = [f"Tên NPC: {name}"]
        if map_name:
            content_parts.append(f"Bản đồ: {map_name}")
        if role:
            content_parts.append(f"Vai trò: {role}")

        documents.append({
            "id": f"npc_{npc_id}",
            "type": "npc",
            "title": name,
            "content": ". ".join(content_parts) + ".",
            "metadata": {
                "npc_id": npc_id,
                "map": map_name,
                "source_file": "npcs.json"
            }
        })
    return documents


def build_quest_documents(quests):
    documents = []
    for quest in quests:
        quest_id = quest.get("id")
        title = quest.get("title", "").strip()
        description = quest.get("description", "").strip()
        npc = quest.get("npc", "").strip()
        map_name = quest.get("map", "").strip()
        required_level = quest.get("required_level", 0)

        if not title:
            continue

        content_parts = [f"Tên nhiệm vụ: {title}"]
        if description:
            content_parts.append(f"Nội dung: {description}")
        if npc:
            content_parts.append(f"NPC liên quan: {npc}")
        if map_name:
            content_parts.append(f"Khu vực: {map_name}")
        content_parts.append(f"Cấp yêu cầu: {required_level}")

        documents.append({
            "id": f"quest_{quest_id}",
            "type": "quest",
            "title": title,
            "content": ". ".join(content_parts) + ".",
            "metadata": {
                "quest_id": quest_id,
                "npc": npc,
                "map": map_name,
                "required_level": required_level,
                "source_file": "quests.json"
            }
        })
    return documents


def build_dialog_documents(dialogs):
    documents = []
    for dialog in dialogs:
        dialog_id = dialog.get("id")
        npc = dialog.get("npc", "").strip()
        text = dialog.get("text", "").strip()
        map_name = dialog.get("map", "").strip()

        if not npc and not text:
            continue

        content_parts = []
        if npc:
            content_parts.append(f"NPC: {npc}")
        if map_name:
            content_parts.append(f"Bản đồ: {map_name}")
        if text:
            content_parts.append(f"Lời thoại: {text}")

        documents.append({
            "id": f"dialog_{dialog_id}",
            "type": "dialog",
            "title": f"Lời thoại của {npc or 'NPC'}",
            "content": ". ".join(content_parts) + ".",
            "metadata": {
                "dialog_id": dialog_id,
                "npc": npc,
                "map": map_name,
                "source_file": "dialogs.json"
            }
        })
    return documents


def deduplicate_documents(documents):
    seen = set()
    result = []

    for doc in documents:
        key = (doc["type"], doc["title"], doc["content"])
        if key in seen:
            continue
        seen.add(key)
        result.append(doc)

    return result


def main():
    items = load_json("items.json")
    npcs = load_json("npcs.json")
    quests = load_json("quests.json")
    dialogs = load_json("dialogs.json")

    xml_item_docs = load_xml_item_documents("item_texts.xml")

    documents = []
    documents.extend(build_item_documents(items))
    documents.extend(build_npc_documents(npcs))
    documents.extend(build_quest_documents(quests))
    documents.extend(build_dialog_documents(dialogs))
    documents.extend(xml_item_docs)

    documents = deduplicate_documents(documents)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)

    print(f"Đã build {len(documents)} documents vào {OUTPUT_FILE}")


if __name__ == "__main__":
    main()