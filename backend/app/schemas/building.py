# backend/app/schemas/building.py
from pydantic import BaseModel, ConfigDict, Field


class BuildingCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    address: str | None = Field(default=None, max_length=255)


class BuildingResponse(BaseModel):
    id: int
    name: str
    address: str | None = None

    model_config = ConfigDict(from_attributes=True)

class BuildingUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    address: str | None = Field(default=None, max_length=255)