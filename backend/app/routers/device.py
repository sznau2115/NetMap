# backend/app/routers/device.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.device import Device
from app.models.floor import Floor
from app.models.ping_history import PingHistory
from app.schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate
from app.schemas.ping import PingHistoryResponse
from app.services.monitor import (
    MAX_HISTORY_PER_DEVICE,
    ping_many,
    save_ping_result,
)
from app.services.ping import ping_host

router = APIRouter(prefix="/api", tags=["Devices"])


@router.get("/floors/{floor_id}/devices", response_model=list[DeviceResponse])
def get_devices(floor_id: int, db: Session = Depends(get_db)):
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    return db.query(Device).filter(Device.floor_id == floor_id).all()


@router.post(
    "/floors/{floor_id}/devices",
    response_model=DeviceResponse,
    status_code=201
)
def create_device(
    floor_id: int,
    data: DeviceCreate,
    db: Session = Depends(get_db)
):
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    device = Device(
        name=data.name,
        device_type=data.device_type,
        ip_address=data.ip_address,
        x=data.x,
        y=data.y,
        floor_id=floor_id
    )

    db.add(device)
    db.commit()
    db.refresh(device)

    return device


@router.patch("/devices/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    data: DeviceUpdate,
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    changes = data.model_dump(exclude_unset=True)

    for field, value in changes.items():
        # Tylko adres IP może być pusty (null), reszta jest wymagana w bazie
        if value is None and field != "ip_address":
            continue
        setattr(device, field, value)

    db.commit()
    db.refresh(device)

    return device


@router.delete("/devices/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    db.delete(device)
    db.commit()

    return {"message": "Device deleted"}


@router.get("/devices/{device_id}/ping")
def check_device_ping(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if not device.ip_address:
        raise HTTPException(status_code=400, detail="Device has no IP address")

    result = ping_host(device.ip_address)
    save_ping_result(db, device.id, result)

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


@router.post("/floors/{floor_id}/ping")
def check_floor_ping(floor_id: int, db: Session = Depends(get_db)):
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    devices = [
        d for d in db.query(Device).filter(Device.floor_id == floor_id).all()
        if d.ip_address
    ]
    names = {d.id: d.name for d in devices}
    ips = {d.id: d.ip_address for d in devices}

    results = []
    for device_id, result in ping_many([(d.id, d.ip_address) for d in devices]):
        save_ping_result(db, device_id, result)
        results.append({
            "device_id": device_id,
            "device_name": names[device_id],
            "ip_address": ips[device_id],
            **result
        })

    return {"floor_id": floor_id, "checked": len(results), "results": results}