
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.services.ping import ping_host
from app.database import get_db
from app.models.device import Device
from app.models.floor import Floor
from app.models.ping_history import PingHistory
from app.schemas.ping import PingHistoryResponse


MAX_HISTORY_PER_DEVICE = 1000

router = APIRouter(prefix="/api", tags=["Devices"])

ALLOWED_TYPES = ["router", "switch", "computer", "phone"]


@router.get("/floors/{floor_id}/devices")
def get_devices(floor_id: int, db: Session = Depends(get_db)):
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    return db.query(Device).filter(Device.floor_id == floor_id).all()


@router.post("/floors/{floor_id}/devices")
def create_device(
    floor_id: int,
    name: str,
    device_type: str,
    ip_address: str | None = None,
    x: float = 0.5,
    y: float = 0.5,
    db: Session = Depends(get_db)
):
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    if device_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Invalid device type")

    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise HTTPException(status_code=400, detail="Coordinates must be between 0 and 1")

    device = Device(
        name=name,
        device_type=device_type,
        ip_address=ip_address,
        x=x,
        y=y,
        floor_id=floor_id
    )

    db.add(device)
    db.commit()
    db.refresh(device)

    return device


@router.get("/devices/{device_id}/ping")
def check_device_ping(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if not device.ip_address:
        raise HTTPException(status_code=400, detail="Device has no IP address")

    result = ping_host(device.ip_address)

    record = PingHistory(
        device_id=device.id,
        status=result["status"],
        latency_ms=result["latency_ms"]
    )
    db.add(record)
    db.commit()

    # Ograniczenie rozmiaru historii: zostaw tylko najnowsze pomiary
    old_ids = (
        db.query(PingHistory.id)
        .filter(PingHistory.device_id == device.id)
        .order_by(PingHistory.checked_at.desc(), PingHistory.id.desc())
        .offset(MAX_HISTORY_PER_DEVICE)
        .all()
    )
    if old_ids:
        db.query(PingHistory).filter(
            PingHistory.id.in_([row[0] for row in old_ids])
        ).delete(synchronize_session=False)
        db.commit()

    return {
        "device_id": device.id,
        "device_name": device.name,
        "ip_address": device.ip_address,
        **result
    }


@router.get(
    "/devices/{device_id}/ping/history",
    response_model=list[PingHistoryResponse]
)
def get_ping_history(
    device_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    limit = max(1, min(limit, MAX_HISTORY_PER_DEVICE))

    return (
        db.query(PingHistory)
        .filter(PingHistory.device_id == device_id)
        .order_by(PingHistory.checked_at.desc(), PingHistory.id.desc())
        .limit(limit)
        .all()
    )