# backend/app/schemas/connection.py
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ConnectionType = Literal["ethernet", "wifi", "fiber"]


class ConnectionCreate(BaseModel):
    source_device_id: int
    target_device_id: int
    connection_type: ConnectionType = "ethernet"
    source_port: str | None = Field(default=None, max_length=50)
    target_port: str | None = Field(default=None, max_length=50)


class ConnectionResponse(BaseModel):
    id: int
    source_device_id: int
    target_device_id: int
    connection_type: str
    discovery_source: str
    source_port: str | None = None
    target_port: str | None = None

    model_config = ConfigDict(from_attributes=True)