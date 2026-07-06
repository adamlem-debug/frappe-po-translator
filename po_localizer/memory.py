import json
from pathlib import Path


class TranslationMemory:
    def __init__(self, path: str = "translation_memory.json"):
        self.path = Path(path)
        self.data = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {}
        with self.path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def get(self, source: str) -> str | None:
        return self.data.get(source)

    def set(self, source: str, target: str) -> None:
        self.data[source] = target

    def save(self) -> None:
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)