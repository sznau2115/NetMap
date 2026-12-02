# backend/app/schemas/device.py
import ipaddress
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

DeviceType = Literal["router", "switch", "computer", "phone"]


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    device_type: DeviceType
    ip_address: str | None = None
    x: float = Field(default=0.5, ge=0, le=1)
    y: float = Field(default=0.5, ge=0, le=1)

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value):
        if value is None or value == "":
            return None
        try:
            ipaddress.ip_address(value)
        except ValueError:
            raise ValueError("Invalid IP address")
        return value




class DeviceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    device_type: DeviceType | None = None
    ip_address: str | None = None
    x: float | None = Field(default=None, ge=0, le=1)
    y: float | None = Field(default=None, ge=0, le=1)

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value):
        if value is None or value == "":
            return None
        try:
            ipaddress.ip_address(value)
        except ValueError:
            raise ValueError("Invalid IP address")
        return value

class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    device_type: DeviceType
    ip_address: str | None
    x: float
    y: float
    floor_id: int

    model_config = ConfigDict(from_attributes=True)