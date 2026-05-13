"""
SalonAI Lite – Music Service
Plays local MP3s from categorised folders using pygame.
Categories: relaxing | upbeat | instrumental | no_music
"""
import os
import random
import threading

from config import get_settings

settings = get_settings()

# ── Lazy pygame init ─────────────────────────────────────────
_pygame_ready = False
_current: dict = {"playing": False, "category": None, "track": None}
_lock = threading.Lock()


def _init_pygame():
    global _pygame_ready
    if _pygame_ready:
        return True
    try:
        import pygame
        pygame.mixer.init()
        _pygame_ready = True
        return True
    except Exception as e:
        print(f"[music] pygame init failed: {e}")
        return False


def _get_tracks(category: str) -> list[str]:
    folder = os.path.join(settings.MUSIC_DIR, category)
    if not os.path.isdir(folder):
        return []
    return [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.lower().endswith((".mp3", ".wav", ".ogg"))
    ]


# ════════════════════════════════════════════════════════════
#  Public API
# ════════════════════════════════════════════════════════════

def play(category: str):
    """Play a random track from the given category folder."""
    if category == "no_music":
        stop()
        return

    if not _init_pygame():
        return

    tracks = _get_tracks(category)
    if not tracks:
        print(f"[music] No tracks found in category: {category}")
        return

    track = random.choice(tracks)

    import pygame
    with _lock:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(track)
        pygame.mixer.music.play(-1)     # loop indefinitely
        _current["playing"]  = True
        _current["category"] = category
        _current["track"]    = os.path.basename(track)

    print(f"[music] ▶  {category} / {os.path.basename(track)}")


def stop():
    if not _pygame_ready:
        return
    import pygame
    with _lock:
        pygame.mixer.music.stop()
        _current["playing"]  = False
        _current["category"] = None
        _current["track"]    = None
    print("[music] ⏹  Stopped.")


def status() -> dict:
    with _lock:
        return dict(_current)
