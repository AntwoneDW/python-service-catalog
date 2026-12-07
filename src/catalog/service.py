from datetime import UTC, datetime
from uuid import uuid4

from catalog.config import get_database_path
from catalog.database import Database
from catalog.exceptions import (
    CatalogValidationError,
    ServiceNotFoundError,
)
from catalog.models import Release, ServiceRegistration
from catalog.repository import CatalogRepository


class CatalogService:
    """Coordinates service registration and release management."""

    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def register_service(
        self,
        *,
        name: str,
        owner: str,
        description: str = "",
    ) -> ServiceRegistration:
        """Validate and register a new software service."""

        normalized_name = name.strip().lower()
        normalized_owner = owner.strip()
        normalized_description = description.strip()

        if not normalized_name or len(normalized_name) > 100:
            raise CatalogValidationError(
                "Service name must contain between 1 and 100 characters."
            )

        if not normalized_owner or len(normalized_owner) > 100:
            raise CatalogValidationError(
                "Service owner must contain between 1 and 100 characters."
            )

        if len(normalized_description) > 1000:
            raise CatalogValidationError(
                "Service description cannot exceed 1000 characters."
            )

        service = ServiceRegistration(
            id=str(uuid4()),
            name=normalized_name,
            owner=normalized_owner,
            description=normalized_description,
            created_at=datetime.now(UTC),
        )

        return self._repository.save_service(service)

    def get_service(
        self,
        service_id: str,
    ) -> ServiceRegistration:
        """Retrieve a registered service or raise a not-found error."""

        service = self._repository.get_service(service_id)

        if service is None:
            raise ServiceNotFoundError(
                f"Service '{service_id}' was not found."
            )

        return service

    def list_services(self) -> list[ServiceRegistration]:
        """Retrieve the current service catalog."""

        return self._repository.list_services()

    def register_release(
        self,
        *,
        service_id: str,
        version: str,
        notes: str = "",
    ) -> Release:
        """Record a new release for an existing service."""

        # Ensure the referenced service exists before recording its release.
        self.get_service(service_id)

        normalized_version = version.strip()
        normalized_notes = notes.strip()

        if not normalized_version or len(normalized_version) > 50:
            raise CatalogValidationError(
                "Release version must contain between 1 and 50 characters."
            )

        if len(normalized_notes) > 2000:
            raise CatalogValidationError(
                "Release notes cannot exceed 2000 characters."
            )

        release = Release(
            id=str(uuid4()),
            service_id=service_id,
            version=normalized_version,
            notes=normalized_notes,
            created_at=datetime.now(UTC),
        )

        return self._repository.save_release(release)

    def list_releases(self, service_id: str) -> list[Release]:
        """Retrieve releases associated with an existing service."""

        self.get_service(service_id)

        return self._repository.list_releases(service_id)


def build_catalog_service() -> CatalogService:
    """Construct the application's default dependency graph."""

    database = Database(get_database_path())
    repository = CatalogRepository(database)

    return CatalogService(repository)