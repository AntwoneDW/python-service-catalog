class CatalogError(Exception):
    """Base exception for catalog application errors."""


class CatalogValidationError(CatalogError):
    """Raised when application input violates catalog rules."""


class ServiceNotFoundError(CatalogError):
    """Raised when a requested service does not exist."""


class DuplicateServiceError(CatalogError):
    """Raised when a service name is already registered."""


class DuplicateReleaseError(CatalogError):
    """Raised when a service version is already registered."""