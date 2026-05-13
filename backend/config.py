from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "SalonAI Lite"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    DATABASE_URL: str = "sqlite:///./data/salon.db"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    FACE_RECOGNITION_MODEL: str = "Facenet512"
    FACE_DISTANCE_THRESHOLD: float = 0.40
    EMBEDDINGS_DIR: str = "./data/embeddings"
    FACES_DIR: str = "./data/faces"

    TTS_ENGINE: str = "kokoro"          # kokoro | coqui
    KOKORO_VOICE: str = "af_heart"
    COQUI_MODEL: str = "tts_models/multilingual/multi-dataset/xtts_v2"

    WHISPER_MODEL: str = "base"
    WHISPER_DEVICE: str = "cpu"

    MUSIC_DIR: str = "./data/music"
    DEFAULT_MUSIC_CATEGORY: str = "relaxing"

    CAMERA_INDEX: int = 0
    DETECTION_INTERVAL_SEC: float = 2.0

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
