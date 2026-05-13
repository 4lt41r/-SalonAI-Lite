"""
Camera router
  GET /camera/stream  → MJPEG stream for the dashboard live feed
  POST /camera/start  → start capture loop
  POST /camera/stop   → stop capture loop
"""
import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse, JSONResponse

from services import camera_service
from database import SessionLocal

router = APIRouter()


async def _mjpeg_generator():
    """Yield MJPEG frames indefinitely."""
    while True:
        frame = camera_service.latest_jpeg()
        if frame:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
            )
        await asyncio.sleep(0.04)   # ~25 fps


@router.get("/stream")
async def stream():
    return StreamingResponse(
        _mjpeg_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@router.post("/start")
async def start_camera():
    loop = asyncio.get_event_loop()
    camera_service.start(SessionLocal, loop)
    return {"ok": True, "message": "Camera started"}


@router.post("/stop")
async def stop_camera():
    camera_service.stop()
    return {"ok": True, "message": "Camera stopped"}
