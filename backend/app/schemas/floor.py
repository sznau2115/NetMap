# backend/app/schemas/floor.py
from pydantic import BaseModel, ConfigDict, Field


class FloorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class FloorResponse(BaseModel):
    id: int
    name: str
    plan_image: str | None = None
    building_id: int

    model_config = ConfigDict(from_attributes=True)

class FloorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)