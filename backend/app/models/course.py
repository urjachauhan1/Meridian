"""Course and Topic models — academic courses and their subtopics."""

import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Course(Base):
    """An academic course being studied by a user.

    Courses group related Topics and serve as the top-level organizational
    unit in Meridian. Each course can have an exam date for countdown tracking.
    """

    __tablename__ = "courses"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Hex color for UI differentiation (e.g. "#6366f1")
    color: Mapped[str] = mapped_column(String(7), default="#6366f1")
    exam_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    # Credit hours for prioritization weighting in AI schedule generation
    credit_hours: Mapped[int] = mapped_column(Integer, default=3)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="courses")  # noqa: F821
    topics: Mapped[list["Topic"]] = relationship(
        "Topic", back_populates="course", cascade="all, delete-orphan"
    )


class Topic(Base):
    """A specific topic or chapter within a course.

    Topics are the atomic unit of study in Meridian. AI-generated schedules
    plan sessions at the topic level. Mastery level is updated after reviews.
    """

    __tablename__ = "topics"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Subjective difficulty rating 1–5 (1=easy, 5=very hard)
    difficulty: Mapped[int] = mapped_column(Integer, default=3)
    # AI-updated mastery level 0.0–1.0 (0=not started, 1=fully mastered)
    mastery_level: Mapped[float] = mapped_column(Float, default=0.0)
    # Whether the user has manually marked this topic as complete
    is_complete: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    course: Mapped["Course"] = relationship("Course", back_populates="topics")
    study_sessions: Mapped[list["StudySession"]] = relationship(  # noqa: F821
        "StudySession", back_populates="topic", cascade="all, delete-orphan"
    )
    flashcards: Mapped[list["Flashcard"]] = relationship(  # noqa: F821
        "Flashcard", back_populates="topic", cascade="all, delete-orphan"
    )
