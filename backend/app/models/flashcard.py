"""Flashcard model — spaced repetition flashcards linked to topics."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Flashcard(Base):
    """A spaced repetition flashcard linked to a topic.

    Uses the SM-2 algorithm fields to schedule future reviews:
    - ease_factor: multiplier for interval growth (starts at 2.5)
    - interval_days: days until next review
    - next_review_at: absolute timestamp of next due review
    """

    __tablename__ = "flashcards"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    topic_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    front: Mapped[str] = mapped_column(Text, nullable=False)
    back: Mapped[str] = mapped_column(Text, nullable=False)
    # SM-2 ease factor — starts at 2.5, minimum 1.3
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5)
    # Days until next review — starts at 1
    interval_days: Mapped[int] = mapped_column(Integer, default=1)
    # Next scheduled review date — null means due immediately
    next_review_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    topic: Mapped["Topic"] = relationship("Topic", back_populates="flashcards")  # noqa: F821
