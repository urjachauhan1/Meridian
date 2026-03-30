"""StudySession model — records of individual study sessions."""

import uuid
from datetime import datetime
from typing import Optional
import enum

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MoodEnum(str, enum.Enum):
    """Self-reported mood/focus level during a study session."""
    focused = "focused"
    distracted = "distracted"
    tired = "tired"
    energized = "energized"


class StudySession(Base):
    """A logged study session for a specific topic.

    Sessions track how long a user studied, their mood, and any notes.
    Duration is stored in minutes for easy aggregation in dashboard queries.
    """

    __tablename__ = "study_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    topic_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    # Precomputed for fast aggregation — set when session ends
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mood: Mapped[Optional[MoodEnum]] = mapped_column(
        Enum(MoodEnum, name="mood_enum"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="study_sessions")  # noqa: F821
    topic: Mapped["Topic"] = relationship("Topic", back_populates="study_sessions")  # noqa: F821
