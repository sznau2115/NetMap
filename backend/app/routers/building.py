# backend/app/routers/building.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.building import Building
from app.schemas.building import (
    BuildingCreate,
    BuildingResponse,
    BuildingUpdate,
)
from app.services.files import delete_plan_file

router = APIRouter(prefix="/api", tags=["Buildings"])


def get_building_or_404(building_id: int, db: Session) -> Building:
    building = db.query(Building).filter(
        Building.id == building_id
    ).first()

    if not building:
        raise HTTPException(status_code=404, detail="Building not found")

    return building


@router.get("/buildings", response_model=list[BuildingResponse])
def get_buildings(db: Session = Depends(get_db)):
    return db.query(Building).all()


@router.get("/buildings/{building_id}", response_model=BuildingResponse)
def get_building(building_id: int, db: Session = Depends(get_db)):
    return get_building_or_404(building_id, db)


@router.post("/buildings", response_model=BuildingResponse, status_code=201)
def create_building(data: BuildingCreate, db: Session = Depends(get_db)):
    building = Building(name=data.name, address=data.address)

    db.add(building)
    db.commit()
    db.refresh(building)

    return building


@router.patch("/buildings/{building_id}", response_model=BuildingResponse)
def update_building(
    building_id: int,
    data: BuildingUpdate,
    db: Session = Depends(get_db)
):
    building = get_building_or_404(building_id, db)

    changes = data.model_dump(exclude_unset=True)

    # name jest wymagane w bazie, więc pustego (null) nie ustawiamy
    if "name" in changes and changes["name"] is not None:
        building.name = changes["name"]
    if "address" in changes:
        building.address = changes["address"]

    db.commit()
    db.refresh(building)

    return building


@router.delete("/buildings/{building_id}")
def delete_building(building_id: int, db: Session = Depends(get_db)):
    building = get_building_or_404(building_id, db)

    # Zapamiętaj pliki planów, bo usunięcie budynku usunie piętra z bazy
    plan_files = [floor.plan_image for floor in building.floors]

    db.delete(building)
    db.commit()

    for plan_image in plan_files:
        delete_plan_file(plan_image)

    return {"message": "Building deleted"}