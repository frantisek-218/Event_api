from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Event, Organizer, Registration
from app.schemas import EventCreate, EventUpdate, EventOut, RegistrationOut

router = APIRouter(prefix="/events", tags=["Events"])


def _event_out(event: Event) -> EventOut:
    count = len(event.registrations)
    data = EventOut.model_validate(event)
    data.registrations_count = count
    return data


@router.post("/", response_model=EventOut, status_code=201,
             summary="Vytvořit akci")
def create_event(data: EventCreate, db: Session = Depends(get_db)):
    org = db.query(Organizer).filter(Organizer.id == data.organizer_id).first()
    if not org:
        raise HTTPException(404, "Organizer not found")
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return _event_out(event)


@router.get("/", response_model=List[EventOut],
            summary="Seznam akcí s filtrováním")
def list_events(
    category: Optional[str] = Query(None, description="Filtr dle kategorie"),
    location: Optional[str] = Query(None, description="Filtr dle místa (obsahuje)"),
    organizer_id: Optional[str] = Query(None, description="Filtr dle pořadatele"),
    date_from: Optional[datetime] = Query(None, description="Akce začínající od (ISO 8601)"),
    date_to: Optional[datetime] = Query(None, description="Akce začínající do (ISO 8601)"),
    available_only: bool = Query(False, description="Pouze akce s volnou kapacitou"),
    include_cancelled: bool = Query(False, description="Včetně zrušených akcí"),
    db: Session = Depends(get_db),
):
    q = db.query(Event)
    if not include_cancelled:
        q = q.filter(Event.is_cancelled == False)
    if category:
        q = q.filter(Event.category.ilike(f"%{category}%"))
    if location:
        q = q.filter(Event.location.ilike(f"%{location}%"))
    if organizer_id:
        q = q.filter(Event.organizer_id == organizer_id)
    if date_from:
        q = q.filter(Event.starts_at >= date_from)
    if date_to:
        q = q.filter(Event.starts_at <= date_to)

    events = q.order_by(Event.starts_at).all()

    result = [_event_out(e) for e in events]

    if available_only:
        result = [e for e in result if e.registrations_count < e.capacity]

    return result


@router.get("/{event_id}", response_model=EventOut,
            summary="Detail akce")
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    return _event_out(event)


@router.put("/{event_id}", response_model=EventOut,
            summary="Upravit akci")
def update_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(event, k, v)
    db.commit()
    db.refresh(event)
    return _event_out(event)


@router.delete("/{event_id}", status_code=204,
               summary="Smazat akci")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    db.delete(event)
    db.commit()


@router.get("/{event_id}/registrations", response_model=List[RegistrationOut],
            summary="Registrace konkrétní akce")
def event_registrations(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    return event.registrations
