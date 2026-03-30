"""Schedule model — AI-generated weekly study plans."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Schedule(Base):
    """An AI-generated study schedule stored as structured JSONB.

    The plan field contains a weekly schedule with daily study blocks,
    topic assignments, time allocations, and AI reasoning. Only one
    schedule per user should be active at a time (is_active=True).

    Example plan structure:
        {
          "week_start": "2024-01-15",
          "total_hours": 20,
          "days": [
            {
              "date": "2024-01-15",
              "day_name": "Monday",
              "sessions": [
                {
                  "topic_id": "...",
                  "topic_name": "Calculus - Derivatives",
                  "course_name": "Math 201",
                  "duration_minutes": 90,
                  "reasoning": "High difficulty, exam in 5 days"
                }
              ]
            }
          ],
          "reasoning": "Prioritized by exam proximity and difficulty"
        }
    """

    __tablename__ = "schedules"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # Structured weekly plan — see docstring for schema
    plan: Mapped[dict] = mapped_column(JSONB, nullable=False)
    # Only one active schedule per user at a time
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="schedules")  # noqa: F821
