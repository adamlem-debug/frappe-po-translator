import json
from pathlib import Path


def load_glossary(path: str | None = None) -> dict:
    glossary_path = Path(path or "glossaries/frappe_cs.json")

    if not glossary_path.exists():
        return {}

    with glossary_path.open("r", encoding="utf-8") as f:
        return json.load(f)