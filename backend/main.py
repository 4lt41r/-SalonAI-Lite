"""
SalonAI Lite – FastAPI entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.websockets import WebSocket, WebSocketDisconnect

from config import get_settings
from database import init_db
from ws_manager import manager

from routers import face, queue, staff, music, camera, voice

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url="/docs" if settings.DEBUG else None,
)

# ── CORS (allow Next.js dev server) ─────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ─────────────────────────────────────────────────
app.include_router(face.router,   prefix="/face",  tags=["face"])
app.include_router(queue.router,  prefix="/queue", tags=["queue"])
app.include_router(staff.router,  prefix="/staff", tags=["staff"])
app.include_router(music.router,  prefix="/music",  tags=["music"])
app.include_router(camera.router, prefix="/camera", tags=["camera"])
app.include_router(voice.router,  prefix="/voice",  tags=["voice"])


# ── WebSocket endpoint ───────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            # Keep alive – client pings if needed
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws)


# ── Startup ──────────────────────────────────────────────────
@app.on_event("startup")
async def startup():
    init_db()
    # Auto-start camera capture loop
    import asyncio
    from services import camera_service
    from database import SessionLocal
    loop = asyncio.get_event_loop()
    camera_service.start(SessionLocal, loop)
    print(f"✅  {settings.APP_NAME} backend started")


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}
