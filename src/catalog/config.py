import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def get_database_path() -> Path:
    """Resolve the shared catalog database location."""

    configured_path = os.getenv("CATALOG_DB_PATH")

    if configured_path:
        path = Path(configured_path).expanduser()

        if not path.is_absolute():
            path = PROJECT_ROOT / path

        return path.resolve()

    return PROJECT_ROOT / "data" / "catalog.sqlite3"