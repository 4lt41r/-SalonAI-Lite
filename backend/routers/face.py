from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.schemas import OnboardCustomerRequest, OnboardStaffRequest, RecognitionResult
from services import face_service

router = APIRouter()


@router.post("/recognize", response_model=RecognitionResult)
async def recognize(image_b64: str, db: Session = Depends(get_db)):
    """Receive a base64 frame from the frontend, return recognition result."""
    return await face_service.recognize(image_b64, db)


@router.post("/onboard/customer")
async def onboard_customer(req: OnboardCustomerRequest, db: Session = Depends(get_db)):
    return await face_service.onboard_customer(req, db)


@router.post("/onboard/staff")
async def onboard_staff(req: OnboardStaffRequest, db: Session = Depends(get_db)):
    return await face_service.onboard_staff(req, db)
