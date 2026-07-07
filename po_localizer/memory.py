import json
import sqlite3
import warnings
from contextlib import closing
from pathlib import Path
from typing import Any


DEFAULT_MEMORY_PATH = "translation_memory.db"
DEFAULT_LEGACY_MEMORY_PATH = "translation_memory.json"

LEGACY_MIGRATION_KEY = "legacy_json_migration_completed"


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
            raw_data = self._load_legacy_json()
            translations, invalid_count = (
                self._validate_legacy_entries(raw_data)
            )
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

    def _load_legacy_json(self) -> Any:
        with self.legacy_json_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            return json.load(file)

    def _validate_legacy_entries(
        self,
        raw_data: Any,
    ) -> tuple[list[tuple[str, str]], int]:
        if not isinstance(raw_data, dict):
            raise ValueError(
                "Legacy translation memory must contain a JSON object."
            )

        translations = []
        invalid_count = 0

        for source, target in raw_data.items():
            if not isinstance(source, str) or not isinstance(
                target,
                str,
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

    def save(self) -> None:
        """
        Preserve compatibility with the translation-memory interface.

        SQLite writes are committed immediately, so no explicit save
        operation is required.
        """