from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Organizer
from app.schemas import OrganizerCreate, OrganizerOut

router = APIRouter(prefix="/organizers", tags=["Organizers"])


@router.post("/", response_model=OrganizerOut, status_code=201,
             summary="Vytvořit pořadatele")
def create_organizer(data: OrganizerCreate, db: Session = Depends(get_db)):
    existing = db.query(Organizer).filter(Organizer.email == data.email).first()
    if existing:
        raise HTTPException(409, f"Organizer with email '{data.email}' already exists")
    org = Organizer(**data.model_dump())
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


@router.get("/", response_model=List[OrganizerOut],
            summary="Seznam pořadatelů")
def list_organizers(db: Session = Depends(get_db)):
    return db.query(Organizer).all()


@router.get("/{organizer_id}", response_model=OrganizerOut,
            summary="Detail pořadatele")
def get_organizer(organizer_id: int, db: Session = Depends(get_db)):
    org = db.query(Organizer).filter(Organizer.id == organizer_id).first()
    if not org:
        raise HTTPException(404, "Organizer not found")
    return org


@router.put("/{organizer_id}", response_model=OrganizerOut,
            summary="Upravit pořadatele")
def update_organizer(organizer_id: int, data: OrganizerCreate, db: Session = Depends(get_db)):
    org = db.query(Organizer).filter(Organizer.id == organizer_id).first()
    if not org:
        raise HTTPException(404, "Organizer not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(org, k, v)
    db.commit()
    db.refresh(org)
    return org


@router.delete("/{organizer_id}", status_code=204,
               summary="Smazat pořadatele")
def delete_organizer(organizer_id: int, db: Session = Depends(get_db)):
    org = db.query(Organizer).filter(Organizer.id == organizer_id).first()
    if not org:
        raise HTTPException(404, "Organizer not found")
    db.delete(org)
    db.commit()
