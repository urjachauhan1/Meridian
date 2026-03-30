"""Pydantic schemas for StudySession endpoints."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.session import MoodEnum


class SessionCreate(BaseModel):
    """Request body for starting a new study session."""

    topic_id: uuid.UUID = Field(description="Topic being studied")
    started_at: datetime = Field(description="Session start timestamp")


class SessionEnd(BaseModel):
    """Request body for ending an active study session."""

    ended_at: datetime = Field(description="Session end timestamp")
    notes: Optional[str] = Field(None, description="Session notes or reflections")
    mood: Optional[MoodEnum] = Field(None, description="Self-reported focus mood")


class SessionResponse(BaseModel):
    """Study session data returned in API responses."""

    id: uuid.UUID = Field(description="Session identifier")
    user_id: uuid.UUID = Field(description="User who logged this session")
    topic_id: uuid.UUID = Field(description="Topic that was studied")
    started_at: datetime = Field(description="Session start time")
    ended_at: Optional[datetime] = Field(description="Session end time (null if active)")
    duration_minutes: Optional[int] = Field(description="Computed duration in minutes")
    notes: Optional[str] = Field(description="Session notes")
    mood: Optional[MoodEnum] = Field(description="Reported mood")
    created_at: datetime = Field(description="Record creation timestamp")

    model_config = {"from_attributes": True}
