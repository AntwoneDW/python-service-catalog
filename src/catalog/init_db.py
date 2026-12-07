from catalog.config import get_database_path
from catalog.database import Database


def main() -> None:
    """Initialize the local catalog database."""

    database = Database(get_database_path())
    database.initialize()

    print(f"Catalog database initialized: {database.path}")


if __name__ == "__main__":
    main()