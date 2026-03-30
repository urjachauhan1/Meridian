"""Pydantic schemas for Flashcard endpoints."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FlashcardCreate(BaseModel):
    """Request body for manually creating a flashcard."""

    topic_id: uuid.UUID = Field(description="Topic this flashcard belongs to")
    front: str = Field(min_length=1, description="Question or prompt on the card front")
    back: str = Field(min_length=1, description="Answer or explanation on the card back")


class FlashcardReview(BaseModel):
    """Request body for submitting a flashcard review rating.

    Rating follows SM-2 convention:
    - 0: Complete blackout (Again)
    - 1: Incorrect but familiar (Hard)
    - 2: Correct with difficulty (Good)
    - 3: Perfect recall (Easy)
    """

    rating: int = Field(ge=0, le=3, description="Recall rating 0 (fail) to 3 (easy)")


class FlashcardResponse(BaseModel):
    """Flashcard data returned in API responses."""

    id: uuid.UUID = Field(description="Flashcard identifier")
    topic_id: uuid.UUID = Field(description="Parent topic identifier")
    front: str = Field(description="Card front (question)")
    back: str = Field(description="Card back (answer)")
    ease_factor: float = Field(description="SM-2 ease factor")
    interval_days: int = Field(description="Days until next review")
    next_review_at: Optional[datetime] = Field(description="Next scheduled review timestamp")
    created_at: datetime = Field(description="Creation timestamp")

    model_config = {"from_attributes": True}


class GenerateFlashcardsRequest(BaseModel):
    """Request body for AI flashcard generation from notes."""

    topic_id: uuid.UUID = Field(description="Topic to link generated flashcards to")
    notes: str = Field(
        min_length=10,
        description="Raw study notes to extract flashcard concepts from",
    )
    max_cards: int = Field(
        default=15,
        ge=3,
        le=30,
        description="Maximum number of flashcards to generate",
    )
