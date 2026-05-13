"""
SalonAI Lite – Database
SQLAlchemy ORM models + session factory for SQLite.
"""
import json
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    create_engine, Column, Integer, String,
    DateTime, Text, ForeignKey, func
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

from config import get_settings

settings = get_settings()

# ── Engine & session ────────────────────────────────────────
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},  # required for SQLite
    echo=settings.DEBUG,
)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


# ── Models ───────────────────────────────────────────────────

class Customer(Base):
    __tablename__ = "customers"

    id                = Column(Integer, primary_key=True, index=True)
    name              = Column(String(100), nullable=False)
    face_embedding    = Column(Text, nullable=True)   # JSON list of floats
    music_preference  = Column(String(30), default="relaxing")
    preferred_barber  = Column(String(100), nullable=True)
    visit_count       = Column(Integer, default=0)
    created_at        = Column(DateTime, default=func.now())

    queue_entries = relationship("QueueEntry", back_populates="customer")

    # helpers
    def get_embedding(self) -> Optional[list]:
        return json.loads(self.face_embedding) if self.face_embedding else None

    def set_embedding(self, vec: list):
        self.face_embedding = json.dumps(vec)


class Staff(Base):
    __tablename__ = "staff"

    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(100), nullable=False)
    staff_type      = Column(String(30), nullable=False)   # barber | stylist | receptionist
    current_status  = Column(String(20), default="offline") # free | busy | offline
    face_embedding  = Column(Text, nullable=True)          # JSON list of floats
    created_at      = Column(DateTime, default=func.now())

    queue_entries = relationship("QueueEntry", back_populates="assigned_staff")

    def get_embedding(self) -> Optional[list]:
        return json.loads(self.face_embedding) if self.face_embedding else None

    def set_embedding(self, vec: list):
        self.face_embedding = json.dumps(vec)


class QueueEntry(Base):
    __tablename__ = "queue"

    id                = Column(Integer, primary_key=True, index=True)
    customer_id       = Column(Integer, ForeignKey("customers.id"), nullable=False)
    assigned_staff_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    status            = Column(String(20), default="waiting")  # waiting | in_service | completed
    created_at        = Column(DateTime, default=func.now())

    customer       = relationship("Customer", back_populates="queue_entries")
    assigned_staff = relationship("Staff",    back_populates="queue_entries")


class VoiceLog(Base):
    """Keeps the last N voice announcements shown in the dashboard."""
    __tablename__ = "voice_log"

    id         = Column(Integer, primary_key=True, index=True)
    message    = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now())


# ── Helpers ──────────────────────────────────────────────────

def init_db():
    """Create all tables if they don't exist."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency – yields a session, always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
