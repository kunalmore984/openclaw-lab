
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent.parent / "review_sources"


def save_source(review_id: int, source_text: str) -> str:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)

    file_path = SOURCE_DIR / f"review_{review_id}.txt"
    file_path.write_text(source_text, encoding="utf-8")

    return str(file_path)


def load_source(file_path: str) -> str:
    path = Path(file_path)
    return path.read_text(encoding="utf-8")
