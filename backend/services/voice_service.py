"""
SalonAI Lite – Voice Service
Primary  : Kokoro TTS  (fast, lightweight, fully offline)
Fallback : Coqui XTTS v2 (richer voice, ~1.5 GB model, opt-in)

All speech is:
  1. Synthesised to a temp WAV / PCM buffer
  2. Played via sounddevice (non-blocking)
  3. Logged to voice_log table + broadcast over WebSocket
"""
import asyncio
import io
import os
import tempfile
import threading
import numpy as np
import sounddevice as sd
import soundfile as sf

from config import get_settings
from ws_manager import manager

settings = get_settings()

# ── Playback lock – one announcement at a time ───────────────
_speak_lock = threading.Lock()

# ── Lazy engine holders ──────────────────────────────────────
_kokoro_pipeline = None
_coqui_tts       = None


# ════════════════════════════════════════════════════════════
#  Engine loaders
# ════════════════════════════════════════════════════════════

def _load_kokoro():
    global _kokoro_pipeline
    if _kokoro_pipeline is not None:
        return _kokoro_pipeline
    try:
        from kokoro import KPipeline
        _kokoro_pipeline = KPipeline(lang_code="a")   # 'a' = American English
        print("✅  Kokoro TTS loaded.")
    except Exception as e:
        print(f"⚠️  Kokoro load failed: {e}")
        _kokoro_pipeline = None
    return _kokoro_pipeline


def _load_coqui():
    global _coqui_tts
    if _coqui_tts is not None:
        return _coqui_tts
    try:
        from TTS.api import TTS
        _coqui_tts = TTS(settings.COQUI_MODEL, gpu=False)
        print("✅  Coqui XTTS v2 loaded.")
    except Exception as e:
        print(f"⚠️  Coqui load failed: {e}")
        _coqui_tts = None
    return _coqui_tts


# ════════════════════════════════════════════════════════════
#  Synthesis helpers
# ════════════════════════════════════════════════════════════

def _synth_kokoro(text: str) -> tuple[np.ndarray, int] | None:
    """
    Returns (audio_array_float32, sample_rate) or None on failure.
    Kokoro yields audio in chunks; we concatenate them.
    """
    pipeline = _load_kokoro()
    if pipeline is None:
        return None
    try:
        chunks = []
        for _, _, audio in pipeline(text, voice=settings.KOKORO_VOICE, speed=1.0):
            if audio is not None:
                chunks.append(audio)
        if not chunks:
            return None
        combined = np.concatenate(chunks)
        return combined, 24000        # Kokoro outputs 24 kHz
    except Exception as e:
        print(f"[voice] Kokoro synth error: {e}")
        return None


def _synth_coqui(text: str) -> tuple[np.ndarray, int] | None:
    """
    Returns (audio_array_float32, sample_rate) or None on failure.
    Coqui writes to a temp file; we read it back as numpy.
    """
    tts = _load_coqui()
    if tts is None:
        return None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp_path = f.name
        tts.tts_to_file(
            text=text,
            file_path=tmp_path,
            language="en",
        )
        audio, sr = sf.read(tmp_path, dtype="float32")
        os.unlink(tmp_path)
        return audio, sr
    except Exception as e:
        print(f"[voice] Coqui synth error: {e}")
        return None


def _play_audio(audio: np.ndarray, sr: int):
    """Play audio synchronously (called from a thread)."""
    with _speak_lock:
        sd.play(audio, samplerate=sr)
        sd.wait()


# ════════════════════════════════════════════════════════════
#  Public API
# ════════════════════════════════════════════════════════════

async def speak(text: str, engine: str | None = None):
    """
    Synthesise and play `text`.
    engine: "kokoro" | "coqui" | None (uses settings.TTS_ENGINE)
    Logs to DB and broadcasts WebSocket event.
    Non-blocking – audio plays in a daemon thread.
    """
    engine = engine or settings.TTS_ENGINE
    print(f"[voice] 🔊 {text}")

    # ── Synthesise ───────────────────────────────────────────
    result = None
    if engine == "kokoro":
        result = _synth_kokoro(text)
        if result is None:
            print("[voice] Kokoro failed, trying Coqui…")
            result = _synth_coqui(text)
    else:
        result = _synth_coqui(text)
        if result is None:
            print("[voice] Coqui failed, trying Kokoro…")
            result = _synth_kokoro(text)

    # ── Play in background thread ────────────────────────────
    if result is not None:
        audio, sr = result
        t = threading.Thread(
            target=_play_audio,
            args=(audio, sr),
            daemon=True,
            name="tts-play",
        )
        t.start()
    else:
        print("[voice] ⚠️  Both TTS engines failed – skipping audio.")

    # ── Log to DB ────────────────────────────────────────────
    await _log_and_broadcast(text)


async def _log_and_broadcast(message: str):
    """Write to voice_log table and push WebSocket event."""
    try:
        from database import SessionLocal, VoiceLog
        db = SessionLocal()
        log = VoiceLog(message=message)
        db.add(log)
        db.commit()
        db.close()
    except Exception as e:
        print(f"[voice] DB log error: {e}")

    await manager.broadcast("voice_log", {"message": message})


# ════════════════════════════════════════════════════════════
#  Pre-built announcement helpers
# ════════════════════════════════════════════════════════════

async def greet_returning_customer(name: str):
    await speak(f"Welcome back, {name}.")

async def greet_new_customer():
    await speak("Welcome. Let's get you registered.")

async def greet_returning_staff(name: str):
    await speak(f"Welcome back, {name}.")

async def announce_staff_free(name: str):
    await speak(f"{name} is now available.")

async def announce_staff_busy(name: str):
    await speak(f"{name} is currently serving a customer.")

async def announce_staff_offline(name: str):
    await speak(f"{name} has left the floor.")

async def announce_queue_called(customer_name: str, staff_name: str):
    await speak(f"{customer_name}, please proceed to {staff_name}.")
