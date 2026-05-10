from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Ticket, TicketStatus
from app.schemas import TicketOut, CheckInResponse

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("/", response_model=List[TicketOut],
            summary="Seznam vstupenek")
def list_tickets(
    status: Optional[TicketStatus] = Query(None, description="Filtr dle stavu vstupenky"),
    db: Session = Depends(get_db),
):
    q = db.query(Ticket)
    if status:
        q = q.filter(Ticket.status == status)
    return q.all()


@router.get("/{ticket_id}", response_model=TicketOut,
            summary="Detail vstupenky")
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    return ticket


@router.get("/by-code/{code}", response_model=TicketOut,
            summary="Vyhledat vstupenku podle kódu")
def get_ticket_by_code(code: str, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.code == code).first()
    if not ticket:
        raise HTTPException(404, f"Ticket with code '{code}' not found")
    return ticket


@router.post("/{ticket_id}/check-in", response_model=CheckInResponse,
             summary="Provést check-in vstupenky (označit jako využitou)")
def check_in(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")

    if ticket.status == TicketStatus.CANCELLED:
        raise HTTPException(400, "Ticket is cancelled and cannot be used for check-in")

    if ticket.status == TicketStatus.USED:
        raise HTTPException(409, f"Ticket was already used at {ticket.used_at.isoformat()}")

    ticket.status = TicketStatus.USED
    ticket.used_at = datetime.utcnow()
    db.commit()
    db.refresh(ticket)

    return CheckInResponse(
        message="Check-in successful. Welcome!",
        ticket=ticket,
    )


@router.post("/by-code/{code}/check-in", response_model=CheckInResponse,
             summary="Provést check-in podle kódu vstupenky")
def check_in_by_code(code: str, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.code == code).first()
    if not ticket:
        raise HTTPException(404, f"Ticket with code '{code}' not found")

    if ticket.status == TicketStatus.CANCELLED:
        raise HTTPException(400, "Ticket is cancelled and cannot be used for check-in")

    if ticket.status == TicketStatus.USED:
        raise HTTPException(409, f"Ticket was already used at {ticket.used_at.isoformat()}")

    ticket.status = TicketStatus.USED
    ticket.used_at = datetime.utcnow()
    db.commit()
    db.refresh(ticket)

    return CheckInResponse(
        message="Check-in successful. Welcome!",
        ticket=ticket,
    )


@router.post("/{ticket_id}/cancel", response_model=TicketOut,
             summary="Zrušit vstupenku")
def cancel_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    if ticket.status == TicketStatus.USED:
        raise HTTPException(400, "Cannot cancel an already used ticket")
    ticket.status = TicketStatus.CANCELLED
    db.commit()
    db.refresh(ticket)
    return ticket
