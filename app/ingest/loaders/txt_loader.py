from typing import List, Dict
from pathlib import Path
from app.ingest.loaders.base_loader import BaseLoader


class TXTLoader(BaseLoader):
    def load(self, path: str) -> List[Dict]:
        file_path = Path(path)

        with open(path, "r", encoding="utf-8") as f:
            text = f.read().strip()

        return [
            {
                "id": file_path.stem,
                "source": "txt",
                "source_file": path,
                "title": file_path.name,
                "content": text,
                "type": "text",
                "metadata": {}
            }
        ]