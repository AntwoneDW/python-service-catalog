import pytest

from catalog.database import Database
from catalog.exceptions import (
    CatalogValidationError,
    DuplicateReleaseError,
    DuplicateServiceError,
    ServiceNotFoundError,
)
from catalog.repository import CatalogRepository
from catalog.service import CatalogService


@pytest.fixture
def catalog_service(tmp_path) -> CatalogService:
    """Provide a fresh persistent catalog for every test."""

    database = Database(tmp_path / "test-catalog.sqlite3")
    database.initialize()

    return CatalogService(CatalogRepository(database))


def test_register_and_retrieve_service(catalog_service):
    registered = catalog_service.register_service(
        name="Checkout-API",
        owner="payments-team",
    )

    retrieved = catalog_service.get_service(registered.id)

    assert retrieved == registered
    assert retrieved.name == "checkout-api"


def test_duplicate_service_name_is_rejected(catalog_service):
    catalog_service.register_service(
        name="checkout-api",
        owner="payments-team",
    )

    with pytest.raises(DuplicateServiceError):
        catalog_service.register_service(
            name="CHECKOUT-API",
            owner="another-team",
        )

    assert len(catalog_service.list_services()) == 1


def test_unknown_service_raises_not_found(catalog_service):
    with pytest.raises(ServiceNotFoundError):
        catalog_service.get_service("unknown-service")


def test_blank_service_name_is_rejected(catalog_service):
    with pytest.raises(CatalogValidationError):
        catalog_service.register_service(
            name="   ",
            owner="payments-team",
        )


def test_register_release(catalog_service):
    service = catalog_service.register_service(
        name="checkout-api",
        owner="payments-team",
    )

    release = catalog_service.register_release(
        service_id=service.id,
        version="2.1.0",
        notes="Improved checkout processing.",
    )

    releases = catalog_service.list_releases(service.id)

    assert releases == [release]
    assert release.version == "2.1.0"


def test_duplicate_release_is_rejected(catalog_service):
    service = catalog_service.register_service(
        name="checkout-api",
        owner="payments-team",
    )

    catalog_service.register_release(
        service_id=service.id,
        version="1.0.0",
    )

    with pytest.raises(DuplicateReleaseError):
        catalog_service.register_release(
            service_id=service.id,
            version="1.0.0",
        )


def test_release_requires_registered_service(catalog_service):
    with pytest.raises(ServiceNotFoundError):
        catalog_service.register_release(
            service_id="unknown-service",
            version="1.0.0",
        )