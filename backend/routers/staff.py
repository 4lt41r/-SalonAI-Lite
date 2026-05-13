from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.schemas import StaffOut, StaffStatusUpdate
from services import staff_service

router = APIRouter()


@router.get("/stats")
def staff_stats(db: Session = Depends(get_db)):
    return staff_service.get_stats(db)


@router.get("/", response_model=List[StaffOut])
def list_staff(db: Session = Depends(get_db)):
    return staff_service.get_all(db)


@router.patch("/{staff_id}/status")
async def update_status(staff_id: int, body: StaffStatusUpdate, db: Session = Depends(get_db)):
    return await staff_service.update_status(staff_id, body.status, db)
