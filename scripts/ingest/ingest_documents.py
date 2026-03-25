import os
import json
from app.ingest.loaders import get_loader

INPUT_PATH = "data/raw"
OUTPUT_FILE = "data/processed/documents.json"


def collect_input_files(input_path: str):
    files = []
    for root, _, filenames in os.walk(input_path):
        for filename in filenames:
            if filename.lower().endswith((".xml", ".txt", ".docx")):
                files.append(os.path.join(root, filename))
    return files


def main():
    input_files = collect_input_files(INPUT_PATH)

    if not input_files:
        print("Không tìm thấy file input nào trong data/raw")
        return

    all_documents = []

    for file_path in input_files:
        print(f"Đang load: {file_path}")
        loader = get_loader(file_path)
        docs = loader.load(file_path)
        all_documents.extend(docs)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_documents, f, ensure_ascii=False, indent=2)

    print(f"Đã lưu {len(all_documents)} documents vào {OUTPUT_FILE}")


if __name__ == "__main__":
    main()