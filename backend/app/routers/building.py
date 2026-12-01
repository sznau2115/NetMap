# backend/app/routers/building.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.building import Building

router = APIRouter(prefix="/api", tags=["Buildings"])


@router.get("/buildings")
def get_buildings(db: Session = Depends(get_db)):
    return db.query(Building).all()


@router.post("/buildings")
def create_building(
    name: str,
    address: str | None = None,
    db: Session = Depends(get_db)
):
    building = Building(name=name, address=address)

    db.add(building)
    db.commit()
    db.refresh(building)

    return building


@router.delete("/buildings/{building_id}")
def delete_building(building_id: int, db: Session = Depends(get_db)):
    building = db.query(Building).filter(
        Building.id == building_id
    ).first()

    if not building:
        raise HTTPException(status_code=404, detail="Building not found")

    db.delete(building)
    db.commit()

    return {"message": "Building deleted"}