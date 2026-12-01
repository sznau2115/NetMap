# backend/app/models/ping_history.py
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class PingHistory(Base):
    __tablename__ = "ping_history"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(
        Integer,
        ForeignKey("devices.id"),
        nullable=False,
        index=True
    )

    checked_at = Column(DateTime, default=utc_now, nullable=False)

    # online / offline
    status = Column(String(10), nullable=False)
    latency_ms = Column(Float, nullable=True)

    device = relationship("Device", back_populates="ping_history")