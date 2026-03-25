from pathlib import Path
from app.ingest.loaders.xml_loader import XMLLoader
from app.ingest.loaders.txt_loader import TXTLoader
from app.ingest.loaders.docx_loader import DOCXLoader


def get_loader(path: str):
    ext = Path(path).suffix.lower()

    if ext == ".xml":
        return XMLLoader()
    if ext == ".txt":
        return TXTLoader()
    if ext == ".docx":
        return DOCXLoader()

    raise ValueError(f"Không hỗ trợ định dạng file: {ext}")