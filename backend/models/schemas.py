from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


# ── Person / Onboarding ─────────────────────────────────────

class OnboardCustomerRequest(BaseModel):
    name: str
    music_preference: Literal["relaxing", "upbeat", "instrumental", "no_music"] = "relaxing"
    preferred_barber: Optional[str] = None
    face_image_b64: str             # base64-encoded JPEG from webcam


class OnboardStaffRequest(BaseModel):
    name: str
    staff_type: Literal["barber", "stylist", "receptionist"]
    face_image_b64: str


# ── Recognition result ──────────────────────────────────────

class RecognitionResult(BaseModel):
    status: Literal["customer", "staff", "unknown"]
    person_id: Optional[int] = None
    name: Optional[str] = None
    confidence: Optional[float] = None
    message: str = ""


# ── Staff ───────────────────────────────────────────────────

class StaffStatusUpdate(BaseModel):
    status: Literal["free", "busy", "offline"]


class StaffOut(BaseModel):
    id: int
    name: str
    staff_type: str
    current_status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Queue ───────────────────────────────────────────────────

class QueueOut(BaseModel):
    id: int
    customer_id: int
    customer_name: str
    assigned_staff_id: Optional[int] = None
    assigned_staff_name: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class QueueStatusUpdate(BaseModel):
    status: Literal["waiting", "in_service", "completed"]


# ── Music ───────────────────────────────────────────────────

class MusicRequest(BaseModel):
    category: Literal["relaxing", "upbeat", "instrumental", "no_music"]


class MusicStatus(BaseModel):
    playing: bool
    category: Optional[str] = None
    track: Optional[str] = None


# ── WebSocket event ─────────────────────────────────────────

class WSEvent(BaseModel):
    event: str          # face_detected | queue_updated | staff_updated | voice_log
    data: dict
