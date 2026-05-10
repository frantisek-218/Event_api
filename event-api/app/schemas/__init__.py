from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator
from app.models import TicketStatus


# ── Organizer ──────────────────────────────────────────────
class OrganizerCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    description: Optional[str] = None


class OrganizerOut(OrganizerCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Event ──────────────────────────────────────────────────
class EventCreate(BaseModel):
    organizer_id: int
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    starts_at: datetime
    ends_at: datetime
    capacity: int
    category: Optional[str] = None

    @field_validator("capacity")
    @classmethod
    def capacity_positive(cls, v):
        if v <= 0:
            raise ValueError("Capacity must be a positive integer")
        return v

    @field_validator("ends_at")
    @classmethod
    def ends_after_starts(cls, v, info):
        if "starts_at" in info.data and v <= info.data["starts_at"]:
            raise ValueError("ends_at must be after starts_at")
        return v


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    capacity: Optional[int] = None
    category: Optional[str] = None
    is_cancelled: Optional[bool] = None


class EventOut(BaseModel):
    id: int
    organizer_id: int
    title: str
    description: Optional[str]
    location: Optional[str]
    starts_at: datetime
    ends_at: datetime
    capacity: int
    category: Optional[str]
    is_cancelled: bool
    created_at: datetime
    registrations_count: int = 0

    class Config:
        from_attributes = True


# ── Visitor ────────────────────────────────────────────────
class VisitorCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None


class VisitorOut(VisitorCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Ticket ─────────────────────────────────────────────────
class TicketOut(BaseModel):
    id: int
    registration_id: int
    code: str
    status: TicketStatus
    issued_at: datetime
    used_at: Optional[datetime]

    class Config:
        from_attributes = True


# ── Registration ───────────────────────────────────────────
class RegistrationCreate(BaseModel):
    event_id: int
    visitor_id: int
    notes: Optional[str] = None


class RegistrationOut(BaseModel):
    id: int
    event_id: int
    visitor_id: int
    registered_at: datetime
    notes: Optional[str]
    ticket: Optional[TicketOut]

    class Config:
        from_attributes = True


class RegistrationDetail(RegistrationOut):
    event: EventOut
    visitor: VisitorOut

    class Config:
        from_attributes = True


# ── Check-in ───────────────────────────────────────────────
class CheckInResponse(BaseModel):
    message: str
    ticket: TicketOut
