from datetime import datetime

from catalog.database import Database
from catalog.exceptions import (
    DuplicateReleaseError,
    DuplicateServiceError,
)
from catalog.models import Release, ServiceRegistration


class CatalogRepository:
    """Provides persistent access to registered services and releases."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def save_service(
        self,
        service: ServiceRegistration,
    ) -> ServiceRegistration:
        """Insert a new service while enforcing unique names."""

        with self._database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO services (
                    id, name, owner, description, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(name) DO NOTHING
                """,
                (
                    service.id,
                    service.name,
                    service.owner,
                    service.description,
                    service.created_at.isoformat(),
                ),
            )

            if cursor.rowcount == 0:
                raise DuplicateServiceError(
                    f"Service '{service.name}' is already registered."
                )

        return service

    def get_service(
        self,
        service_id: str,
    ) -> ServiceRegistration | None:
        """Retrieve a service by its internal identifier."""

        with self._database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM services WHERE id = ?",
                (service_id,),
            ).fetchone()

        if row is None:
            return None

        return self._map_service(row)

    def list_services(self) -> list[ServiceRegistration]:
        """Retrieve all registered services in name order."""

        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM services ORDER BY name"
            ).fetchall()

        return [self._map_service(row) for row in rows]

    def save_release(self, release: Release) -> Release:
        """Persist a release without duplicating a service version."""

        with self._database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO releases (
                    id, service_id, version, notes, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(service_id, version) DO NOTHING
                """,
                (
                    release.id,
                    release.service_id,
                    release.version,
                    release.notes,
                    release.created_at.isoformat(),
                ),
            )

            if cursor.rowcount == 0:
                raise DuplicateReleaseError(
                    f"Version '{release.version}' is already registered."
                )

        return release

    def list_releases(self, service_id: str) -> list[Release]:
        """Retrieve recorded releases for a registered service."""

        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM releases
                WHERE service_id = ?
                ORDER BY created_at DESC
                """,
                (service_id,),
            ).fetchall()

        return [self._map_release(row) for row in rows]

    @staticmethod
    def _map_service(row) -> ServiceRegistration:
        """Translate a database row into a domain object."""

        return ServiceRegistration(
            id=row["id"],
            name=row["name"],
            owner=row["owner"],
            description=row["description"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    @staticmethod
    def _map_release(row) -> Release:
        """Translate a release row into a domain object."""

        return Release(
            id=row["id"],
            service_id=row["service_id"],
            version=row["version"],
            notes=row["notes"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )