from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Visitor
from app.schemas import VisitorCreate, VisitorOut, RegistrationOut

router = APIRouter(prefix="/visitors", tags=["Visitors"])


@router.post("/", response_model=VisitorOut, status_code=201,
             summary="Zaregistrovat návštěvníka")
def create_visitor(data: VisitorCreate, db: Session = Depends(get_db)):
    existing = db.query(Visitor).filter(Visitor.email == data.email).first()
    if existing:
        raise HTTPException(409, f"Visitor with email '{data.email}' already exists")
    visitor = Visitor(**data.model_dump())
    db.add(visitor)
    db.commit()
    db.refresh(visitor)
    return visitor


@router.get("/", response_model=List[VisitorOut],
            summary="Seznam návštěvníků")
def list_visitors(db: Session = Depends(get_db)):
    return db.query(Visitor).all()


@router.get("/{visitor_id}", response_model=VisitorOut,
            summary="Detail návštěvníka")
def get_visitor(visitor_id: int, db: Session = Depends(get_db)):
    visitor = db.query(Visitor).filter(Visitor.id == visitor_id).first()
    if not visitor:
        raise HTTPException(404, "Visitor not found")
    return visitor


@router.put("/{visitor_id}", response_model=VisitorOut,
            summary="Upravit návštěvníka")
def update_visitor(visitor_id: int, data: VisitorCreate, db: Session = Depends(get_db)):
    visitor = db.query(Visitor).filter(Visitor.id == visitor_id).first()
    if not visitor:
        raise HTTPException(404, "Visitor not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(visitor, k, v)
    db.commit()
    db.refresh(visitor)
    return visitor


@router.delete("/{visitor_id}", status_code=204,
               summary="Smazat návštěvníka")
def delete_visitor(visitor_id: int, db: Session = Depends(get_db)):
    visitor = db.query(Visitor).filter(Visitor.id == visitor_id).first()
    if not visitor:
        raise HTTPException(404, "Visitor not found")
    db.delete(visitor)
    db.commit()


@router.get("/{visitor_id}/registrations", response_model=List[RegistrationOut],
            summary="Registrace konkrétního návštěvníka")
def visitor_registrations(visitor_id: int, db: Session = Depends(get_db)):
    visitor = db.query(Visitor).filter(Visitor.id == visitor_id).first()
    if not visitor:
        raise HTTPException(404, "Visitor not found")
    return visitor.registrations
