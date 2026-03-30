"""Pydantic schemas for Schedule endpoints."""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class GenerateScheduleRequest(BaseModel):
    """Request body for AI schedule generation."""

    available_hours_per_day: dict[str, float] = Field(
        description="Available study hours per day. Keys: 'monday' through 'sunday'",
        example={
            "monday": 3.0,
            "tuesday": 2.0,
            "wednesday": 3.0,
            "thursday": 2.0,
            "friday": 1.5,
            "saturday": 4.0,
            "sunday": 2.0,
        },
    )
    week_start_date: str = Field(
        description="ISO date string for the Monday of the target week (YYYY-MM-DD)"
    )


class ScheduleResponse(BaseModel):
    """Schedule data returned in API responses."""

    id: uuid.UUID = Field(description="Schedule identifier")
    user_id: uuid.UUID = Field(description="Owner user identifier")
    generated_at: datetime = Field(description="When the schedule was generated")
    plan: dict[str, Any] = Field(description="Structured weekly study plan (JSONB)")
    is_active: bool = Field(description="Whether this is the current active schedule")

    model_config = {"from_attributes": True}
