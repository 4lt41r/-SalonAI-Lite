"""
SalonAI Lite – Camera Service
Runs an OpenCV capture loop in a background thread.
Every DETECTION_INTERVAL_SEC seconds it:
  1. Grabs a frame
  2. Detects faces (Haar cascade – fast, CPU only)
  3. Crops + base64-encodes the largest face
  4. Calls face_service.recognize()

The frontend gets the live MJPEG stream via /camera/stream.
"""
import asyncio
import base64
import io
import threading
import time
import cv2
import numpy as np
from PIL import Image

from config import get_settings

settings = get_settings()

# ── Haar cascade (bundled with OpenCV) ──────────────────────
_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ── Shared state ────────────────────────────────────────────
_cap: cv2.VideoCapture | None = None
_latest_frame: bytes | None = None   # JPEG bytes of latest annotated frame
_running = False
_lock = threading.Lock()


def _frame_to_b64(frame_rgb: np.ndarray) -> str:
    img = Image.fromarray(frame_rgb)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=70)
    return base64.b64encode(buf.getvalue()).decode()


def _annotate(frame: np.ndarray, faces) -> np.ndarray:
    """Draw green boxes around detected faces."""
    out = frame.copy()
    for (x, y, w, h) in faces:
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 220, 100), 2)
    return out


def _capture_loop(db_factory, loop: asyncio.AbstractEventLoop):
    """Runs in a daemon thread. db_factory() returns a fresh DB session."""
    global _latest_frame, _running

    cap = cv2.VideoCapture(settings.CAMERA_INDEX)
    if not cap.isOpened():
        print("⚠️  Camera not found – capture loop exiting.")
        return

    last_recognition = 0.0

    while _running:
        ok, bgr = cap.read()
        if not ok:
            time.sleep(0.1)
            continue

        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

        faces = _cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
        )

        annotated = _annotate(rgb, faces)

        # Store JPEG for MJPEG stream
        _, jpeg = cv2.imencode(".jpg", cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR))
        with _lock:
            _latest_frame = jpeg.tobytes()

        # Throttle recognition attempts
        now = time.time()
        if len(faces) > 0 and (now - last_recognition) >= settings.DETECTION_INTERVAL_SEC:
            last_recognition = now

            # Crop largest face
            (x, y, w, h) = max(faces, key=lambda r: r[2] * r[3])
            face_crop = rgb[y:y+h, x:x+w]
            b64 = _frame_to_b64(face_crop)

            # Schedule recognition coroutine on the event loop
            db = db_factory()
            try:
                from services.face_service import recognize
                future = asyncio.run_coroutine_threadsafe(
                    recognize(b64, db), loop
                )
                future.result(timeout=10)
            except Exception as e:
                print(f"[camera] recognition error: {e}")
            finally:
                db.close()

        time.sleep(0.03)   # ~30 fps display

    cap.release()


def start(db_factory, loop: asyncio.AbstractEventLoop):
    global _running
    if _running:
        return
    _running = True
    t = threading.Thread(
        target=_capture_loop,
        args=(db_factory, loop),
        daemon=True,
        name="camera-loop",
    )
    t.start()
    print("📷  Camera loop started.")


def stop():
    global _running
    _running = False


def latest_jpeg() -> bytes | None:
    with _lock:
        return _latest_frame
