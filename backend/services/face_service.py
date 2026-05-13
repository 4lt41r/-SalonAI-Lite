"""
SalonAI Lite – Face Recognition Service
Uses DeepFace for embeddings + cosine similarity for matching.
Unknown faces trigger onboarding flow.
"""
import base64
import io
import json
import os
import numpy as np
from PIL import Image
from typing import Optional, Tuple

from sqlalchemy.orm import Session

from config import get_settings
from database import Customer, Staff, VoiceLog
from models.schemas import (
    RecognitionResult,
    OnboardCustomerRequest,
    OnboardStaffRequest,
)
from ws_manager import manager

settings = get_settings()

# ── Lazy-load DeepFace (heavy import) ───────────────────────
_deepface = None

def _get_deepface():
    global _deepface
    if _deepface is None:
        from deepface import DeepFace
        _deepface = DeepFace
    return _deepface


# ── Image helpers ────────────────────────────────────────────

def b64_to_numpy(b64: str) -> np.ndarray:
    """Decode a base64 JPEG/PNG string to an RGB numpy array."""
    if "," in b64:
        b64 = b64.split(",", 1)[1]          # strip data:image/... prefix
    raw = base64.b64decode(b64)
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    return np.array(img)


def extract_embedding(img: np.ndarray) -> Optional[list]:
    """
    Extract a face embedding vector using DeepFace.
    Returns None if no face is detected.
    """
    DeepFace = _get_deepface()
    try:
        result = DeepFace.represent(
            img_path=img,
            model_name=settings.FACE_RECOGNITION_MODEL,
            enforce_detection=True,
            detector_backend="opencv",
        )
        return result[0]["embedding"]
    except Exception:
        return None


# ── Similarity ───────────────────────────────────────────────

def cosine_similarity(a: list, b: list) -> float:
    va, vb = np.array(a), np.array(b)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    if denom == 0:
        return 0.0
    return float(np.dot(va, vb) / denom)


def find_match(
    embedding: list,
    db: Session,
) -> Tuple[Optional[str], Optional[int], Optional[float]]:
    """
    Search customers then staff for the closest embedding match.
    Returns (role, person_id, similarity) or ("unknown", None, None).
    """
    best_role, best_id, best_sim = "unknown", None, 0.0

    # Check customers
    for c in db.query(Customer).all():
        stored = c.get_embedding()
        if stored is None:
            continue
        sim = cosine_similarity(embedding, stored)
        if sim > best_sim:
            best_sim, best_id, best_role = sim, c.id, "customer"

    # Check staff
    for s in db.query(Staff).all():
        stored = s.get_embedding()
        if stored is None:
            continue
        sim = cosine_similarity(embedding, stored)
        if sim > best_sim:
            best_sim, best_id, best_role = sim, s.id, "staff"

    threshold = 1.0 - settings.FACE_DISTANCE_THRESHOLD
    if best_sim >= threshold:
        return best_role, best_id, best_sim

    return "unknown", None, None


# ── Main recognition entry point ─────────────────────────────

async def recognize(image_b64: str, db: Session) -> RecognitionResult:
    img = b64_to_numpy(image_b64)
    embedding = extract_embedding(img)

    if embedding is None:
        return RecognitionResult(status="unknown", message="No face detected")

    role, person_id, confidence = find_match(embedding, db)

    if role == "unknown":
        await manager.broadcast("face_detected", {
            "status": "unknown",
            "message": "Unknown face – onboarding required",
        })
        return RecognitionResult(
            status="unknown",
            message="Unknown face – please onboard",
        )

    if role == "customer":
        customer = db.query(Customer).filter(Customer.id == person_id).first()
        customer.visit_count += 1
        db.commit()

        # Auto-add to queue (imported here to avoid circular)
        from services.queue_service import add_to_queue
        await add_to_queue(customer.id, db)

        # Voice greeting via voice service
        from services.voice_service import speak
        await speak(f"Welcome back, {customer.name}.")

        await manager.broadcast("face_detected", {
            "status": "customer",
            "name": customer.name,
            "id": customer.id,
            "music_preference": customer.music_preference,
        })

        # Auto-play preferred music
        from services.music_service import play
        play(customer.music_preference)

        return RecognitionResult(
            status="customer",
            person_id=customer.id,
            name=customer.name,
            confidence=confidence,
            message=f"Welcome back, {customer.name}.",
        )

    # role == "staff"
    staff = db.query(Staff).filter(Staff.id == person_id).first()
    staff.current_status = "free"
    db.commit()

    from services.voice_service import speak
    await speak(f"Welcome back, {staff.name}.")

    from services.staff_service import broadcast_status
    await broadcast_status(staff, db)

    return RecognitionResult(
        status="staff",
        person_id=staff.id,
        name=staff.name,
        confidence=confidence,
        message=f"Welcome back, {staff.name}. Marked as available.",
    )


# ── Onboarding ───────────────────────────────────────────────

async def onboard_customer(req: OnboardCustomerRequest, db: Session) -> dict:
    img = b64_to_numpy(req.face_image_b64)
    embedding = extract_embedding(img)
    if embedding is None:
        return {"ok": False, "error": "No face detected in image. Please retake."}

    customer = Customer(
        name=req.name,
        music_preference=req.music_preference,
        preferred_barber=req.preferred_barber,
    )
    customer.set_embedding(embedding)
    db.add(customer)
    db.commit()
    db.refresh(customer)

    from services.voice_service import speak
    await speak(f"Welcome, {customer.name}. You are now registered.")

    await manager.broadcast("face_detected", {
        "status": "customer",
        "name": customer.name,
        "id": customer.id,
        "onboarded": True,
    })

    return {"ok": True, "customer_id": customer.id, "name": customer.name}


async def onboard_staff(req: OnboardStaffRequest, db: Session) -> dict:
    img = b64_to_numpy(req.face_image_b64)
    embedding = extract_embedding(img)
    if embedding is None:
        return {"ok": False, "error": "No face detected in image. Please retake."}

    staff = Staff(
        name=req.name,
        staff_type=req.staff_type,
        current_status="free",
    )
    staff.set_embedding(embedding)
    db.add(staff)
    db.commit()
    db.refresh(staff)

    from services.voice_service import speak
    await speak(f"Welcome, {staff.name}. You have been registered as {staff.staff_type}.")

    await manager.broadcast("staff_updated", {
        "id": staff.id,
        "name": staff.name,
        "staff_type": staff.staff_type,
        "current_status": "free",
    })

    return {"ok": True, "staff_id": staff.id, "name": staff.name}
