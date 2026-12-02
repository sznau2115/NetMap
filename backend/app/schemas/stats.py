# backend/app/schemas/stats.py
from pydantic import BaseModel


class StatsResponse(BaseModel):
    buildings: int
    floors: int
    devices: int
    connections: int
    online_devices: int