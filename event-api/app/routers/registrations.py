import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.models import Registration, Event, Visitor, Ticket, TicketStatus
from app.schemas import RegistrationCreate, RegistrationOut, RegistrationDetail

router = APIRouter(prefix="/registrations", tags=["Registrations"])


def _generate_ticket_code(registration_id: int) -> str:
    short = str(registration_id).zfill(6)
    return f"TKT-{short}"


@router.post("/", response_model=RegistrationDetail, status_code=201,
             summary="Vytvořit registraci (automaticky vydá vstupenku)")
def create_registration(data: RegistrationCreate, db: Session = Depends(get_db)):
    # Existence checks
    event = db.query(Event).filter(Event.id == data.event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")

    visitor = db.query(Visitor).filter(Visitor.id == data.visitor_id).first()
    if not visitor:
        raise HTTPException(404, "Visitor not found")

    # Business rules
    if event.is_cancelled:
        raise HTTPException(400, "Cannot register for a cancelled event")

    if event.starts_at < datetime.utcnow():
        raise HTTPException(400, "Cannot register for a past event")

    current_count = db.query(Registration).filter(Registration.event_id == data.event_id).count()
    if current_count >= event.capacity:
        raise HTTPException(409, f"Event is fully booked (capacity: {event.capacity})")

    duplicate = (
        db.query(Registration)
        .filter(Registration.event_id == data.event_id, Registration.visitor_id == data.visitor_id)
        .first()
    )
    if duplicate:
        raise HTTPException(409, "Visitor is already registered for this event")

    # Create registration
    reg = Registration(**data.model_dump())
    db.add(reg)
    db.flush()  # get reg.id before commit

    # Auto-generate ticket
    ticket = Ticket(
        registration_id=reg.id,
        code=_generate_ticket_code(reg.id),
        status=TicketStatus.VALID,
    )
    db.add(ticket)
    db.commit()
    db.refresh(reg)
    return reg


@router.get("/", response_model=List[RegistrationOut],
            summary="Seznam všech registrací")
def list_registrations(db: Session = Depends(get_db)):
    return db.query(Registration).order_by(Registration.registered_at.desc()).all()


@router.get("/{registration_id}", response_model=RegistrationDetail,
            summary="Detail registrace")
def get_registration(registration_id: int, db: Session = Depends(get_db)):
    reg = db.query(Registration).filter(Registration.id == registration_id).first()
    if not reg:
        raise HTTPException(404, "Registration not found")
    return reg


@router.delete("/{registration_id}", status_code=204,
               summary="Zrušit registraci")
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    reg = db.query(Registration).filter(Registration.id == registration_id).first()
    if not reg:
        raise HTTPException(404, "Registration not found")
    db.delete(reg)
    db.commit()
