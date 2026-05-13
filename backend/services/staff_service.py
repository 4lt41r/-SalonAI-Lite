"""
SalonAI Lite – Staff Service
Handles:
  - Listing all staff + current status
  - Manual status updates (free / busy / offline)
  - Voice announcements on every transition
  - WebSocket broadcasts
"""
from typing import List

from sqlalchemy.orm import Session

from database import Staff
from models.schemas import StaffOut
from ws_manager import manager


# ════════════════════════════════════════════════════════════
#  Helpers
# ════════════════════════════════════════════════════════════

def _staff_out(s: Staff) -> StaffOut:
    return StaffOut(
        id=s.id,
        name=s.name,
        staff_type=s.staff_type,
        current_status=s.current_status,
        created_at=s.created_at,
    )


async def broadcast_status(staff: Staff, db: Session):
    """Broadcast current staff state over WebSocket (no status change)."""
    await manager.broadcast("staff_updated", {
        "id": staff.id,
        "name": staff.name,
        "staff_type": staff.staff_type,
        "current_status": staff.current_status,
    })


# ════════════════════════════════════════════════════════════
#  Public API
# ════════════════════════════════════════════════════════════

def get_all(db: Session) -> List[StaffOut]:
    return [_staff_out(s) for s in db.query(Staff).order_by(Staff.name).all()]


def get_stats(db: Session) -> dict:
    """Counts by status – used by the dashboard widget."""
    all_staff = db.query(Staff).all()
    free    = sum(1 for s in all_staff if s.current_status == "free")
    busy    = sum(1 for s in all_staff if s.current_status == "busy")
    offline = sum(1 for s in all_staff if s.current_status == "offline")
    return {
        "total": len(all_staff),
        "free": free,
        "busy": busy,
        "offline": offline,
    }


async def update_status(staff_id: int, new_status: str, db: Session) -> dict:
    """
    Update a staff member's status.
    Fires the correct voice announcement and WebSocket event.

    Transitions:
      any  → free     : "Rahul is now available."
      any  → busy     : "Rahul is currently serving a customer."
      any  → offline  : "Rahul has left the floor."
    """
    staff = db.query(Staff).filter(Staff.id == staff_id).first()
    if not staff:
        return {"ok": False, "error": "Staff not found"}

    old_status = staff.current_status
    staff.current_status = new_status
    db.commit()
    db.refresh(staff)

    # ── Voice announcement ───────────────────────────────────
    from services.voice_service import (
        announce_staff_free,
        announce_staff_busy,
        announce_staff_offline,
    )

    if new_status == "free":
        await announce_staff_free(staff.name)
    elif new_status == "busy":
        await announce_staff_busy(staff.name)
    elif new_status == "offline":
        await announce_staff_offline(staff.name)

    # ── WebSocket broadcast ──────────────────────────────────
    await manager.broadcast("staff_updated", {
        "id": staff.id,
        "name": staff.name,
        "staff_type": staff.staff_type,
        "current_status": new_status,
        "previous_status": old_status,
    })

    return {"ok": True, "staff": _staff_out(staff).model_dump(mode="json")}


async def mark_all_offline(db: Session):
    """
    Utility: call on backend shutdown to reset all staff to offline.
    Prevents stale 'free' states after a restart.
    """
    for s in db.query(Staff).filter(Staff.current_status != "offline").all():
        s.current_status = "offline"
    db.commit()
    print("🔴  All staff marked offline.")
