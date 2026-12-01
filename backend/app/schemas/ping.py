# backend/app/schemas/ping.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PingHistoryResponse(BaseModel):
    id: int
    device_id: int
    checked_at: datetime
    status: str
    latency_ms: float | None = None

    model_config = ConfigDict(from_attributes=True)