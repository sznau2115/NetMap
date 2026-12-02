from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.building import Building
from app.models.device import Device
from app.models.floor import Floor
from app.models.ping_history import PingHistory
from app.models.building import Building
from app.models.floor import Floor
from app.models.connection import Connection
from app.schemas.stats import StatsResponse


router = APIRouter(prefix="/api", tags=["Stats"])

@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    last_ids = select(func.max(PingHistory.id)).group_by(PingHistory.device_id).subquery()
    online = (
        db.query(func.count(PingHistory.id))
        .filter(PingHistory.id.in_(last_ids))
        .filter(PingHistory.status == "online")
        .scalar()
    )
    return {
        "buildings": db.query(func.count(Building.id)).scalar(),
        "floors": db.query(func.count(Floor.id)).scalar(),
        "devices": db.query(func.count(Device.id)).scalar(),
        "connections": db.query(func.count(Connection.id)).scalar(),
        "online_devices": online or 0 ,
    }