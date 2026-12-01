# backend/app/routers/connection.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.connection import Connection
from app.models.device import Device
from app.models.floor import Floor
from app.schemas.connection import ConnectionCreate, ConnectionResponse

router = APIRouter(prefix="/api", tags=["Connections"])


@router.get(
    "/floors/{floor_id}/connections",
    response_model=list[ConnectionResponse]
)
def get_connections(floor_id: int, db: Session = Depends(get_db)):
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    return (
        db.query(Connection)
        .join(Device, Connection.source_device_id == Device.id)
        .filter(Device.floor_id == floor_id)
        .all()
    )


@router.post(
    "/connections",
    response_model=ConnectionResponse,
    status_code=201
)
def create_connection(data: ConnectionCreate, db: Session = Depends(get_db)):
    if data.source_device_id == data.target_device_id:
        raise HTTPException(
            status_code=400,
            detail="Source and target devices cannot be the same"
        )

    source = db.query(Device).filter(
        Device.id == data.source_device_id
    ).first()
    target = db.query(Device).filter(
        Device.id == data.target_device_id
    ).first()

    if not source or not target:
        raise HTTPException(
            status_code=404,
            detail="One or both devices not found"
        )

    if source.floor_id != target.floor_id:
        raise HTTPException(
            status_code=400,
            detail="Devices must be on the same floor"
        )

    connection = Connection(
        source_device_id=data.source_device_id,
        target_device_id=data.target_device_id,
        connection_type=data.connection_type,
        discovery_source="manual",
        source_port=data.source_port,
        target_port=data.target_port
    )

    db.add(connection)
    db.commit()
    db.refresh(connection)

    return connection


@router.delete("/connections/{connection_id}")
def delete_connection(connection_id: int, db: Session = Depends(get_db)):
    connection = db.query(Connection).filter(
        Connection.id == connection_id
    ).first()

    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")

    db.delete(connection)
    db.commit()

    return {"message": "Connection deleted"}