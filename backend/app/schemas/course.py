"""Pydantic schemas for Course and Topic endpoints."""

import uuid
from datetime import datetime, date
from typing import Optional

from pydantic import BaseModel, Field


class TopicCreate(BaseModel):
    """Request body for creating a new topic within a course."""

    title: str = Field(min_length=1, max_length=255, description="Topic title")
    description: Optional[str] = Field(None, description="Optional topic description")
    difficulty: int = Field(default=3, ge=1, le=5, description="Difficulty 1 (easy) to 5 (hard)")


class TopicUpdate(BaseModel):
    """Request body for updating an existing topic."""

    title: Optional[str] = Field(None, max_length=255, description="Updated title")
    description: Optional[str] = Field(None, description="Updated description")
    difficulty: Optional[int] = Field(None, ge=1, le=5, description="Updated difficulty")
    mastery_level: Optional[float] = Field(None, ge=0.0, le=1.0, description="Updated mastery")
    is_complete: Optional[bool] = Field(None, description="Mark as complete/incomplete")


class TopicResponse(BaseModel):
    """Topic data returned in API responses."""

    id: uuid.UUID = Field(description="Unique topic identifier")
    course_id: uuid.UUID = Field(description="Parent course identifier")
    title: str = Field(description="Topic title")
    description: Optional[str] = Field(description="Topic description")
    difficulty: int = Field(description="Difficulty rating 1–5")
    mastery_level: float = Field(description="AI-tracked mastery 0.0–1.0")
    is_complete: bool = Field(description="Whether manually marked complete")
    created_at: datetime = Field(description="Creation timestamp")

    model_config = {"from_attributes": True}


class CourseCreate(BaseModel):
    """Request body for creating a new course."""

    name: str = Field(min_length=1, max_length=255, description="Course name")
    description: Optional[str] = Field(None, description="Course description")
    color: str = Field(default="#6366f1", pattern=r"^#[0-9a-fA-F]{6}$", description="Hex color")
    exam_date: Optional[date] = Field(None, description="Exam date for countdown tracking")
    credit_hours: int = Field(default=3, ge=1, le=6, description="Credit hours (1–6)")


class CourseUpdate(BaseModel):
    """Request body for updating an existing course."""

    name: Optional[str] = Field(None, max_length=255, description="Updated course name")
    description: Optional[str] = Field(None, description="Updated description")
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$", description="Updated color")
    exam_date: Optional[date] = Field(None, description="Updated exam date")
    credit_hours: Optional[int] = Field(None, ge=1, le=6, description="Updated credit hours")


class CourseResponse(BaseModel):
    """Course data returned in API responses, including nested topics."""

    id: uuid.UUID = Field(description="Unique course identifier")
    user_id: uuid.UUID = Field(description="Owner user identifier")
    name: str = Field(description="Course name")
    description: Optional[str] = Field(description="Course description")
    color: str = Field(description="UI color hex code")
    exam_date: Optional[date] = Field(description="Upcoming exam date")
    credit_hours: int = Field(description="Credit hours")
    topics: list[TopicResponse] = Field(default_factory=list, description="Nested topics")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")

    model_config = {"from_attributes": True}


class CourseSummary(BaseModel):
    """Lightweight course summary without topics — for list views."""

    id: uuid.UUID
    name: str
    color: str
    exam_date: Optional[date]
    credit_hours: int
    topic_count: int = 0

    model_config = {"from_attributes": True}
