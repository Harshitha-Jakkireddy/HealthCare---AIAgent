"""
SQLAlchemy models and DB helpers for Healthcare Monitoring AI Agent.
Provides:
- User
- Medication
- HealthRecord
- FitnessRecord
- MedTaken
- get_engine_and_session()
- init_db()
"""

import os
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    create_engine,
)
from sqlalchemy.orm import (
    declarative_base,
    relationship,
    sessionmaker,
)

# Base declarative class
Base = declarative_base()


# ==========================
# Models
# ==========================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    dob = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    medications = relationship(
        "Medication",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    health_records = relationship(
        "HealthRecord",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    fitness_records = relationship(
        "FitnessRecord",
        back_populates="user",
        cascade="all, delete-orphan"
    )


class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    name = Column(String, nullable=False)

    dose = Column(String, nullable=True)

    # chatbot.py expects "times"
    times = Column(String, nullable=True)

    frequency = Column(String, default="Daily")

    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    user = relationship(
        "User",
        back_populates="medications"
    )


class HealthRecord(Base):
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    recorded_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    type = Column(String, nullable=False)

    value = Column(String, nullable=False)

    notes = Column(Text, nullable=True)

    user = relationship(
        "User",
        back_populates="health_records"
    )


class FitnessRecord(Base):
    __tablename__ = "fitness_records"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    steps = Column(Integer, nullable=True)

    calories = Column(Integer, nullable=True)

    date = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    notes = Column(Text, nullable=True)

    user = relationship(
        "User",
        back_populates="fitness_records"
    )


class MedTaken(Base):
    __tablename__ = "med_taken"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    medication_id = Column(
        Integer,
        ForeignKey("medications.id"),
        nullable=False
    )

    taken_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    note = Column(Text, nullable=True)


# ==========================
# Database Helpers
# ==========================

def get_engine_and_session(db_url: Optional[str] = None):
    """
    Returns:
        engine, SessionLocal
    """

    if db_url is None:
        db_path = os.getenv("DB_PATH", "sqlite:///health.db")

        if db_path == "health.db":
            db_url = "sqlite:///health.db"
        else:
            db_url = db_path

    connect_args = {}

    if db_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}

    engine = create_engine(
        db_url,
        connect_args=connect_args
    )

    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False
    )

    return engine, SessionLocal


def init_db(db_url: Optional[str] = None):
    """
    Create tables if they don't exist.
    """

    engine, _ = get_engine_and_session(db_url)

    Base.metadata.create_all(bind=engine)