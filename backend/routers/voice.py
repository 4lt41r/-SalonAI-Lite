from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db, VoiceLog

router = APIRouter()


@router.get("/logs")
def get_logs(limit: int = 30, db: Session = Depends(get_db)):
    logs = (
        db.query(VoiceLog)
        .order_by(VoiceLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {"id": l.id, "message": l.message, "created_at": l.created_at}
        for l in reversed(logs)
    ]
