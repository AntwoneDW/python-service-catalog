import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class Database:
    """Manages SQLite connections and initial schema creation."""

    def __init__(self, path: Path) -> None:
        self.path = path

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Provide a connection with transactional cleanup."""

        connection = sqlite3.connect(
            self.path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        # SQLite foreign key enforcement is connection-specific.
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            # Commit successful operations and roll back failures.
            with connection:
                yield connection

        finally:
            connection.close()

    def initialize(self) -> None:
        """Create the initial database schema if it does not exist."""

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.connect() as connection:
            # WAL mode improves concurrency between readers and writers.
            connection.execute("PRAGMA journal_mode = WAL")

            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS services (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    owner TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS releases (
                    id TEXT PRIMARY KEY,
                    service_id TEXT NOT NULL,
                    version TEXT NOT NULL,
                    notes TEXT NOT NULL,
                    created_at TEXT NOT NULL,

                    FOREIGN KEY (service_id)
                        REFERENCES services(id),

                    UNIQUE (service_id, version)
                );

                CREATE INDEX IF NOT EXISTS idx_releases_service
                    ON releases(service_id);
                """
            )