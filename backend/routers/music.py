from fastapi import APIRouter

from models.schemas import MusicRequest, MusicStatus
from services import music_service

router = APIRouter()


@router.post("/play")
def play(req: MusicRequest):
    music_service.play(req.category)
    return {"ok": True, "category": req.category}


@router.post("/stop")
def stop():
    music_service.stop()
    return {"ok": True}


@router.get("/status", response_model=MusicStatus)
def status():
    return music_service.status()
