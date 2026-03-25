from typing import List, Dict
from pathlib import Path
from docx import Document
from app.ingest.loaders.base_loader import BaseLoader


class DOCXLoader(BaseLoader):
    def load(self, path: str) -> List[Dict]:
        file_path = Path(path)
        doc = Document(path)

        paragraphs = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                paragraphs.append(text)

        content = "\n".join(paragraphs)

        return [
            {
                "id": file_path.stem,
                "source": "docx",
                "source_file": path,
                "title": file_path.name,
                "content": content,
                "type": "document",
                "metadata": {}
            }
        ]