import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_GLOSSARY_PATH = "glossaries/frappe_cs.json"


@dataclass(frozen=True)
class GlossaryImportResult:
    imported: int
    skipped: int
    invalid: int


class Glossary:
    def __init__(self, path: str | Path = DEFAULT_GLOSSARY_PATH):
        self.path = Path(path)

    def load(self) -> dict[str, str]:
        if not self.path.exists():
            return {}

        data = self._load_json(self.path)
        entries, invalid = self._validate_entries(data)

        if invalid:
            raise ValueError(
                f"Glossary contains {invalid} invalid entries."
            )

        return dict(entries)

    def list_entries(
        self,
        query: str | None = None,
    ) -> list[tuple[str, str]]:
        entries = self.load().items()

        if query is None:
            return sorted(entries, key=lambda item: item[0].casefold())

        normalized = query.casefold()
        return sorted(
            (
                (source, target)
                for source, target in entries
                if normalized in source.casefold()
                or normalized in target.casefold()
            ),
            key=lambda item: item[0].casefold(),
        )

    def set(self, source: str, target: str) -> None:
        if not source:
            raise ValueError("Glossary source term cannot be empty.")

        entries = self.load()
        entries[source] = target
        self._write(entries)

    def remove(self, source: str) -> bool:
        entries = self.load()

        if source not in entries:
            return False

        del entries[source]
        self._write(entries)
        return True

    def import_json(
        self,
        path: str | Path,
        *,
        overwrite: bool = False,
    ) -> GlossaryImportResult:
        data = self._load_json(Path(path))
        imported_entries, invalid = self._validate_entries(data)
        glossary = self.load()

        imported = 0
        skipped = 0

        for source, target in imported_entries:
            if source in glossary and not overwrite:
                skipped += 1
                continue

            glossary[source] = target
            imported += 1

        self._write(glossary)

        return GlossaryImportResult(
            imported=imported,
            skipped=skipped,
            invalid=invalid,
        )

    def export_json(self, path: str | Path) -> int:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)

        entries = self.load()
        self._write(entries, destination)

        return len(entries)

    def _load_json(self, path: Path) -> Any:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _validate_entries(
        self,
        data: Any,
    ) -> tuple[list[tuple[str, str]], int]:
        if not isinstance(data, dict):
            raise ValueError("Glossary JSON must contain an object.")

        entries: list[tuple[str, str]] = []
        invalid = 0

        for source, target in data.items():
            if (
                not isinstance(source, str)
                or not isinstance(target, str)
                or not source
            ):
                invalid += 1
                continue

            entries.append((source, target))

        return entries, invalid

    def _write(
        self,
        entries: dict[str, str],
        path: Path | None = None,
    ) -> None:
        destination = path or self.path
        destination.parent.mkdir(parents=True, exist_ok=True)

        ordered = dict(
            sorted(
                entries.items(),
                key=lambda item: item[0].casefold(),
            )
        )

        with destination.open("w", encoding="utf-8") as file:
            json.dump(
                ordered,
                file,
                ensure_ascii=False,
                indent=2,
            )
            file.write("\n")


def load_glossary(path: str | None = None) -> dict[str, str]:
    return Glossary(path or DEFAULT_GLOSSARY_PATH).load()
