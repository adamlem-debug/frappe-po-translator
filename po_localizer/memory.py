import sqlite3
from contextlib import closing
from pathlib import Path


DEFAULT_MEMORY_PATH = "translation_memory.db"


class TranslationMemory:
    def __init__(self, path: str | Path = DEFAULT_MEMORY_PATH):
        self.path = Path(path)
        self._initialize_database()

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
            connection.commit()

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