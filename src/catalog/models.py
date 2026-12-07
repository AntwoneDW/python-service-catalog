from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ServiceRegistration:
    """Represents a software service registered in the catalog."""

    id: str
    name: str
    owner: str
    description: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class Release:
    """Represents a recorded release of a registered service."""

    id: str
    service_id: str
    version: str
    notes: str
    created_at: datetime