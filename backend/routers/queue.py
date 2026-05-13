from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.schemas import QueueOut, QueueStatusUpdate
from services import queue_service

router = APIRouter()


@router.get("/stats")
def queue_stats(db: Session = Depends(get_db)):
    return queue_service.queue_stats(db)


@router.get("/", response_model=List[QueueOut])
def list_queue(db: Session = Depends(get_db)):
    return queue_service.get_active_queue(db)


@router.post("/{queue_id}/status")
async def update_status(queue_id: int, body: QueueStatusUpdate, db: Session = Depends(get_db)):
    return await queue_service.update_status(queue_id, body.status, db)


@router.delete("/{queue_id}")
async def remove_from_queue(queue_id: int, db: Session = Depends(get_db)):
    return await queue_service.remove(queue_id, db)
