# backend/app/routers/floor.py
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.building import Building
from app.models.floor import Floor
from app.schemas.floor import FloorCreate, FloorResponse, FloorUpdate
from app.services.files import UPLOAD_DIR, delete_plan_file

router = APIRouter(prefix="/api", tags=["Floors"])


def get_floor_or_404(floor_id: int, db: Session) -> Floor:
    floor = db.query(Floor).filter(Floor.id == floor_id).first()

    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found")

    return floor


@router.get(
    "/buildings/{building_id}/floors",
    response_model=list[FloorResponse]
)
def get_floors(building_id: int, db: Session = Depends(get_db)):
    building = db.query(Building).filter(
        Building.id == building_id
    ).first()

    if not building:
        raise HTTPException(status_code=404, detail="Building not found")

    return db.query(Floor).filter(Floor.building_id == building_id).all()


@router.post(
    "/buildings/{building_id}/floors",
    response_model=FloorResponse,
    status_code=201
)
def create_floor(
    building_id: int,
    data: FloorCreate,
    db: Session = Depends(get_db)
):
    building = db.query(Building).filter(
        Building.id == building_id
    ).first()

    if not building:
        raise HTTPException(status_code=404, detail="Building not found")

    floor = Floor(name=data.name, building_id=building_id)

    db.add(floor)
    db.commit()
    db.refresh(floor)

    return floor


@router.get("/floors/{floor_id}", response_model=FloorResponse)
def get_floor(floor_id: int, db: Session = Depends(get_db)):
    return get_floor_or_404(floor_id, db)


@router.patch("/floors/{floor_id}", response_model=FloorResponse)
def update_floor(
    floor_id: int,
    data: FloorUpdate,
    db: Session = Depends(get_db)
):
    floor = get_floor_or_404(floor_id, db)

    floor.name = data.name

    db.commit()
    db.refresh(floor)

    return floor


@router.delete("/floors/{floor_id}")
def delete_floor(floor_id: int, db: Session = Depends(get_db)):
    floor = get_floor_or_404(floor_id, db)

    plan_image = floor.plan_image

    db.delete(floor)
    db.commit()

    delete_plan_file(plan_image)

    return {"message": "Floor deleted"}


@router.post("/floors/{floor_id}/plan")
async def upload_floor_plan(
    floor_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    floor = get_floor_or_404(floor_id, db)

    extension = Path(file.filename).suffix.lower()

    if extension not in [".png", ".jpg", ".jpeg"]:
        raise HTTPException(
            status_code=400,
            detail="Only PNG and JPG files are allowed"
        )

    content = await file.read()

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File is too large (maximum 10 MB)"
        )

    filename = f"{uuid.uuid4().hex}{extension}"
    (UPLOAD_DIR / filename).write_bytes(content)

    old_plan = floor.plan_image
    floor.plan_image = f"/uploads/{filename}"

    db.commit()
    db.refresh(floor)

    # Stary plik kasujemy dopiero po udanym zapisie nowego
    delete_plan_file(old_plan)

    return {
        "message": "Floor plan uploaded",
        "plan_image": floor.plan_image
    }