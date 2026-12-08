from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CreateServiceRequest(BaseModel):
    """HTTP request contract for service registration."""

    name: str = Field(min_length=1, max_length=100)
    owner: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=1000)


class ServiceResponse(BaseModel):
    """Public representation of a registered service."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    owner: str
    description: str
    created_at: datetime


class CreateReleaseRequest(BaseModel):
    """HTTP request contract for release registration."""

    version: str = Field(min_length=1, max_length=50)
    notes: str = Field(default="", max_length=2000)


class ReleaseResponse(BaseModel):
    """Public representation of a recorded release."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    service_id: str
    version: str
    notes: str
    created_at: datetime