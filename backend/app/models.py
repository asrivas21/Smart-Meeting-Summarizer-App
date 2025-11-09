"""
Database models for the Smart Meeting Summarizer application.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User model for authentication and ownership."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    meetings = relationship("Meeting", back_populates="user")


class Meeting(Base):
    """Meeting model representing a recorded meeting session."""
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    duration_seconds = Column(Integer, nullable=True)
    status = Column(String, default="queued", nullable=False)  # queued, processing, completed, failed
    participants = Column(Text, nullable=True)  # Free text field for participant names/emails

    # Relationships
    user = relationship("User", back_populates="meetings")
    audio_asset = relationship("AudioAsset", back_populates="meeting", uselist=False)
    transcript = relationship("Transcript", back_populates="meeting", uselist=False)
    summary = relationship("Summary", back_populates="meeting", uselist=False)
    tasks = relationship("Task", back_populates="meeting", cascade="all, delete-orphan")


class AudioAsset(Base):
    """Audio file storage metadata."""
    __tablename__ = "audio_assets"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False, unique=True)
    s3_url = Column(String, nullable=False)
    format = Column(String, nullable=False)  # mp3, wav, m4a
    size_bytes = Column(Integer, nullable=False)

    # Relationships
    meeting = relationship("Meeting", back_populates="audio_asset")


class Transcript(Base):
    """Transcript model storing transcription results."""
    __tablename__ = "transcripts"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False, unique=True)
    text = Column(Text, nullable=False)  # Full transcript text
    segments_json = Column(JSON, nullable=True)  # Segments with timestamps
    diarized = Column(Boolean, default=False, nullable=False)  # Whether speaker diarization was used

    # Relationships
    meeting = relationship("Meeting", back_populates="transcript")


class Summary(Base):
    """Summary model storing LLM-generated summary and decisions."""
    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False, unique=True)
    summary_json = Column(JSON, nullable=False)  # Contains summary bullets and decisions

    # Relationships
    meeting = relationship("Meeting", back_populates="summary")


class Task(Base):
    """Action item/task extracted from meeting."""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    text = Column(String, nullable=False)
    owner = Column(String, nullable=True)
    due_date = Column(DateTime, nullable=True)
    status = Column(String, default="open", nullable=False)  # open, done
    confidence = Column(Float, nullable=False)  # 0.0 to 1.0
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    meeting = relationship("Meeting", back_populates="tasks")

