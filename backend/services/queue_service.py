"""
SalonAI Lite – Queue Service
Handles:
  - Adding customers to the queue (auto-assign free staff)
  - Status transitions: waiting → in_service → completed
  - WebSocket broadcasts on every change
"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from database import Customer, Staff, QueueEntry
from models.schemas import QueueOut
from ws_manager import manager


# ════════════════════════════════════════════════════════════
#  Internal helpers
# ════════════════════════════════════════════════════════════

def _queue_out(entry: QueueEntry) -> QueueOut:
    return QueueOut(
        id=entry.id,
        customer_id=entry.customer_id,
        customer_name=entry.customer.name,
        assigned_staff_id=entry.assigned_staff_id,
        assigned_staff_name=(
            entry.assigned_staff.name if entry.assigned_staff else None
        ),
        status=entry.status,
        created_at=entry.created_at,
    )


def _find_free_staff(db: Session, preferred_name: Optional[str] = None) -> Optional[Staff]:
    """
    Return a free staff member.
    Tries the customer's preferred barber first, falls back to any free staff.
    """
    if preferred_name:
        match = (
            db.query(Staff)
            .filter(
                Staff.name.ilike(preferred_name),
                Staff.current_status == "free",
            )
            .first()
        )
        if match:
            return match

    return db.query(Staff).filter(Staff.current_status == "free").first()


def _already_in_queue(customer_id: int, db: Session) -> bool:
    """Prevent duplicate active queue entries for the same customer."""
    return (
        db.query(QueueEntry)
        .filter(
            QueueEntry.customer_id == customer_id,
            QueueEntry.status.in_(["waiting", "in_service"]),
        )
        .first()
        is not None
    )


# ════════════════════════════════════════════════════════════
#  Public API
# ════════════════════════════════════════════════════════════

async def add_to_queue(customer_id: int, db: Session) -> Optional[QueueOut]:
    """
    Add a recognised customer to the queue.
    Auto-assigns the first free staff member (honouring preferred barber).
    Skips if customer already has an active entry.
    """
    if _already_in_queue(customer_id, db):
        return None

    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        return None

    free_staff = _find_free_staff(db, customer.preferred_barber)

    entry = QueueEntry(
        customer_id=customer_id,
        assigned_staff_id=free_staff.id if free_staff else None,
        status="waiting",
    )
    db.add(entry)

    # Mark assigned staff as busy immediately
    if free_staff:
        free_staff.current_status = "busy"

    db.commit()
    db.refresh(entry)

    out = _queue_out(entry)

    # Broadcast queue update
    await manager.broadcast("queue_updated", out.model_dump(mode="json"))

    # Voice announcement
    if free_staff:
        from services.voice_service import announce_queue_called
        await announce_queue_called(customer.name, free_staff.name)

        from services.voice_service import announce_staff_busy
        await announce_staff_busy(free_staff.name)

    return out


async def update_status(queue_id: int, new_status: str, db: Session) -> dict:
    """
    Transition a queue entry status.
    When completed → mark assigned staff as free again.
    """
    entry = db.query(QueueEntry).filter(QueueEntry.id == queue_id).first()
    if not entry:
        return {"ok": False, "error": "Queue entry not found"}

    old_status = entry.status
    entry.status = new_status

    staff_freed = None
    if new_status == "completed" and entry.assigned_staff:
        entry.assigned_staff.current_status = "free"
        staff_freed = entry.assigned_staff

    db.commit()
    db.refresh(entry)

    out = _queue_out(entry)
    await manager.broadcast("queue_updated", out.model_dump(mode="json"))

    # Voice: staff now free
    if staff_freed:
        from services.voice_service import announce_staff_free
        await announce_staff_free(staff_freed.name)

        await manager.broadcast("staff_updated", {
            "id": staff_freed.id,
            "name": staff_freed.name,
            "current_status": "free",
        })

    return {"ok": True, "entry": out.model_dump(mode="json")}


async def remove(queue_id: int, db: Session) -> dict:
    """Hard-delete a queue entry (e.g. customer left without service)."""
    entry = db.query(QueueEntry).filter(QueueEntry.id == queue_id).first()
    if not entry:
        return {"ok": False, "error": "Not found"}

    # Free up assigned staff
    if entry.assigned_staff and entry.assigned_staff.current_status == "busy":
        entry.assigned_staff.current_status = "free"
        from services.voice_service import announce_staff_free
        await announce_staff_free(entry.assigned_staff.name)

    db.delete(entry)
    db.commit()

    await manager.broadcast("queue_updated", {"deleted_id": queue_id})
    return {"ok": True}


def get_active_queue(db: Session) -> List[QueueOut]:
    """Return all waiting + in_service entries, oldest first."""
    entries = (
        db.query(QueueEntry)
        .filter(QueueEntry.status.in_(["waiting", "in_service"]))
        .order_by(QueueEntry.created_at)
        .all()
    )
    return [_queue_out(e) for e in entries]


def queue_stats(db: Session) -> dict:
    """Snapshot counts for the dashboard."""
    waiting    = db.query(QueueEntry).filter(QueueEntry.status == "waiting").count()
    in_service = db.query(QueueEntry).filter(QueueEntry.status == "in_service").count()
    completed  = db.query(QueueEntry).filter(QueueEntry.status == "completed").count()
    return {
        "waiting": waiting,
        "in_service": in_service,
        "completed_today": completed,
        "total_active": waiting + in_service,
    }
