from typing import Annotated

from fastapi import Depends, FastAPI, Request, status
from fastapi.responses import JSONResponse

from catalog.exceptions import (
    CatalogError,
    CatalogValidationError,
    DuplicateReleaseError,
    DuplicateServiceError,
    ServiceNotFoundError,
)
from catalog.service import CatalogService, build_catalog_service
from rest_api.schemas import (
    CreateReleaseRequest,
    CreateServiceRequest,
    ReleaseResponse,
    ServiceResponse,
)


def create_app(
    catalog_service: CatalogService | None = None,
) -> FastAPI:
    """Construct the REST application with configurable dependencies."""

    app = FastAPI(
        title="Service Catalog REST API",
        version="0.1.0",
    )

    service = (
        catalog_service
        if catalog_service is not None
        else build_catalog_service()
    )

    def get_service() -> CatalogService:
        """Expose the configured application service to route handlers."""

        return service

    @app.exception_handler(CatalogError)
    async def handle_catalog_error(
        request: Request,
        exc: CatalogError,
    ) -> JSONResponse:
        """Translate application errors into HTTP responses."""

        if isinstance(exc, ServiceNotFoundError):
            status_code = status.HTTP_404_NOT_FOUND

        elif isinstance(
            exc,
            (DuplicateServiceError, DuplicateReleaseError),
        ):
            status_code = status.HTTP_409_CONFLICT

        elif isinstance(exc, CatalogValidationError):
            status_code = status.HTTP_422_UNPROCESSABLE_ENTITY

        else:
            return JSONResponse(
                status_code=500,
                content={"detail": "An unexpected catalog error occurred."},
            )

        return JSONResponse(
            status_code=status_code,
            content={"detail": str(exc)},
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        """Return process health."""

        return {"status": "UP", "application": "rest-api"}

    @app.post(
        "/services",
        response_model=ServiceResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def register_service(
        request: CreateServiceRequest,
        catalog: Annotated[CatalogService, Depends(get_service)],
    ) -> ServiceResponse:
        """Register a software service in the catalog."""

        registered = catalog.register_service(
            name=request.name,
            owner=request.owner,
            description=request.description,
        )

        return ServiceResponse.model_validate(registered)

    @app.get(
        "/services",
        response_model=list[ServiceResponse],
    )
    def list_services(
        catalog: Annotated[CatalogService, Depends(get_service)],
    ) -> list[ServiceResponse]:
        """Retrieve all registered software services."""

        return [
            ServiceResponse.model_validate(item)
            for item in catalog.list_services()
        ]

    @app.get(
        "/services/{service_id}",
        response_model=ServiceResponse,
    )
    def get_registered_service(
        service_id: str,
        catalog: Annotated[CatalogService, Depends(get_service)],
    ) -> ServiceResponse:
        """Retrieve a software service by its identifier."""

        return ServiceResponse.model_validate(
            catalog.get_service(service_id)
        )

    @app.post(
        "/services/{service_id}/releases",
        response_model=ReleaseResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def register_release(
        service_id: str,
        request: CreateReleaseRequest,
        catalog: Annotated[CatalogService, Depends(get_service)],
    ) -> ReleaseResponse:
        """Record a new release for an existing service."""

        release = catalog.register_release(
            service_id=service_id,
            version=request.version,
            notes=request.notes,
        )

        return ReleaseResponse.model_validate(release)

    @app.get(
        "/services/{service_id}/releases",
        response_model=list[ReleaseResponse],
    )
    def list_releases(
        service_id: str,
        catalog: Annotated[CatalogService, Depends(get_service)],
    ) -> list[ReleaseResponse]:
        """Retrieve all releases associated with a service."""

        return [
            ReleaseResponse.model_validate(item)
            for item in catalog.list_releases(service_id)
        ]

    return app


app = create_app()