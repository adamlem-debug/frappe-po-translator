import json
import sqlite3
import warnings
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_MEMORY_PATH = "translation_memory.db"
DEFAULT_LEGACY_MEMORY_PATH = "translation_memory.json"

LEGACY_MIGRATION_KEY = "legacy_json_migration_completed"


@dataclass(frozen=True)
class MemoryEntry:
    source: str
    target: str
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class ImportResult:
    imported: int
    skipped: int
    invalid: int


@dataclass(frozen=True)
class MemoryStatistics:
    path: Path
    entries: int
    database_size_bytes: int
    oldest_created_at: str | None
    newest_updated_at: str | None


class TranslationMemory:
    def __init__(
        self,
        path: str | Path = DEFAULT_MEMORY_PATH,
        legacy_json_path: str | Path | None = DEFAULT_LEGACY_MEMORY_PATH,
    ):
        self.path = Path(path)
        self.legacy_json_path = (
            Path(legacy_json_path)
            if legacy_json_path is not None
            else None
        )

        self._initialize_database()
        self._migrate_legacy_json()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_database(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)

        with closing(self._connect()) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS translations (
                    source TEXT PRIMARY KEY,
                    target TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )

            connection.commit()

    def _migrate_legacy_json(self) -> None:
        if self.legacy_json_path is None:
            return

        if not self.legacy_json_path.is_file():
            return

        with closing(self._connect()) as connection:
            if self._migration_is_complete(connection):
                return

        try:
            raw_data = self._load_json_object(self.legacy_json_path)
            translations, invalid_count = self._validate_entries(raw_data)
        except (
            OSError,
            json.JSONDecodeError,
            ValueError,
        ) as error:
            warnings.warn(
                (
                    "Could not migrate legacy translation memory "
                    f"from {self.legacy_json_path}: {error}"
                ),
                RuntimeWarning,
                stacklevel=2,
            )
            return

        if invalid_count:
            warnings.warn(
                (
                    f"Skipped {invalid_count} invalid entries while "
                    "migrating legacy translation memory."
                ),
                RuntimeWarning,
                stacklevel=2,
            )

        with closing(self._connect()) as connection:
            try:
                connection.execute("BEGIN")

                connection.executemany(
                    """
                    INSERT OR IGNORE INTO translations (
                        source,
                        target
                    )
                    VALUES (?, ?)
                    """,
                    translations,
                )

                connection.execute(
                    """
                    INSERT INTO metadata (
                        key,
                        value
                    )
                    VALUES (?, ?)
                    ON CONFLICT(key) DO UPDATE SET
                        value = excluded.value
                    """,
                    (LEGACY_MIGRATION_KEY, "1"),
                )

                connection.commit()
            except sqlite3.Error:
                connection.rollback()
                raise

    def _migration_is_complete(
        self,
        connection: sqlite3.Connection,
    ) -> bool:
        row = connection.execute(
            """
            SELECT value
            FROM metadata
            WHERE key = ?
            """,
            (LEGACY_MIGRATION_KEY,),
        ).fetchone()

        return row is not None and row["value"] == "1"

    def _load_json_object(self, path: Path) -> Any:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _validate_entries(
        self,
        raw_data: Any,
    ) -> tuple[list[tuple[str, str]], int]:
        if not isinstance(raw_data, dict):
            raise ValueError(
                "Translation memory JSON must contain an object."
            )

        translations: list[tuple[str, str]] = []
        invalid_count = 0

        for source, target in raw_data.items():
            if (
                not isinstance(source, str)
                or not isinstance(target, str)
                or not source
            ):
                invalid_count += 1
                continue

            translations.append((source, target))

        return translations, invalid_count

    def get(self, source: str) -> str | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT target
                FROM translations
                WHERE source = ?
                """,
                (source,),
            ).fetchone()

        if row is None:
            return None

        return str(row["target"])

    def set(self, source: str, target: str) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                """
                INSERT INTO translations (
                    source,
                    target
                )
                VALUES (?, ?)
                ON CONFLICT(source) DO UPDATE SET
                    target = excluded.target,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (source, target),
            )
            connection.commit()

    def search(
        self,
        query: str,
        limit: int = 20,
    ) -> list[MemoryEntry]:
        if limit <= 0:
            raise ValueError("limit must be greater than zero")

        pattern = f"%{self._escape_like(query)}%"

        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT
                    source,
                    target,
                    created_at,
                    updated_at
                FROM translations
                WHERE source LIKE ? ESCAPE '\\' COLLATE NOCASE
                   OR target LIKE ? ESCAPE '\\' COLLATE NOCASE
                ORDER BY updated_at DESC, source COLLATE NOCASE
                LIMIT ?
                """,
                (pattern, pattern, limit),
            ).fetchall()

        return [
            MemoryEntry(
                source=str(row["source"]),
                target=str(row["target"]),
                created_at=str(row["created_at"]),
                updated_at=str(row["updated_at"]),
            )
            for row in rows
        ]

    def import_json(
        self,
        path: str | Path,
        *,
        overwrite: bool = False,
    ) -> ImportResult:
        import_path = Path(path)
        raw_data = self._load_json_object(import_path)
        translations, invalid_count = self._validate_entries(raw_data)

        imported = 0
        skipped = 0

        with closing(self._connect()) as connection:
            try:
                connection.execute("BEGIN")

                for source, target in translations:
                    if overwrite:
                        cursor = connection.execute(
                            """
                            INSERT INTO translations (
                                source,
                                target
                            )
                            VALUES (?, ?)
                            ON CONFLICT(source) DO UPDATE SET
                                target = excluded.target,
                                updated_at = CURRENT_TIMESTAMP
                            """,
                            (source, target),
                        )
                        imported += cursor.rowcount
                    else:
                        cursor = connection.execute(
                            """
                            INSERT OR IGNORE INTO translations (
                                source,
                                target
                            )
                            VALUES (?, ?)
                            """,
                            (source, target),
                        )

                        if cursor.rowcount == 1:
                            imported += 1
                        else:
                            skipped += 1

                connection.commit()
            except sqlite3.Error:
                connection.rollback()
                raise

        return ImportResult(
            imported=imported,
            skipped=skipped,
            invalid=invalid_count,
        )

    def export_json(self, path: str | Path) -> int:
        export_path = Path(path)
        export_path.parent.mkdir(parents=True, exist_ok=True)

        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT source, target
                FROM translations
                ORDER BY source COLLATE NOCASE
                """
            ).fetchall()

        data = {
            str(row["source"]): str(row["target"])
            for row in rows
        }

        with export_path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2,
            )
            file.write("\n")

        return len(data)

    def statistics(self) -> MemoryStatistics:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT
                    COUNT(*) AS entries,
                    MIN(created_at) AS oldest_created_at,
                    MAX(updated_at) AS newest_updated_at
                FROM translations
                """
            ).fetchone()

        return MemoryStatistics(
            path=self.path,
            entries=int(row["entries"]),
            database_size_bytes=(
                self.path.stat().st_size
                if self.path.exists()
                else 0
            ),
            oldest_created_at=(
                str(row["oldest_created_at"])
                if row["oldest_created_at"] is not None
                else None
            ),
            newest_updated_at=(
                str(row["newest_updated_at"])
                if row["newest_updated_at"] is not None
                else None
            ),
        )

    def clear(self) -> int:
        with closing(self._connect()) as connection:
            try:
                connection.execute("BEGIN")
                row = connection.execute(
                    "SELECT COUNT(*) AS entries FROM translations"
                ).fetchone()
                deleted = int(row["entries"])
                connection.execute("DELETE FROM translations")
                connection.commit()
            except sqlite3.Error:
                connection.rollback()
                raise

        return deleted

    def save(self) -> None:
        """
        Preserve compatibility with the translation-memory interface.

        SQLite writes are committed immediately, so no explicit save
        operation is required.
        """

    def _escape_like(self, value: str) -> str:
        return (
            value.replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
