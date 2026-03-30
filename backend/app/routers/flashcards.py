"""Flashcards router — create, review, and manage spaced repetition cards."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError
from app.database import get_db
from app.models.course import Course, Topic
from app.models.flashcard import Flashcard
from app.models.user import User
from app.schemas.flashcard import FlashcardCreate, FlashcardResponse, FlashcardReview
from app.services.flashcard_service import apply_sm2

router = APIRouter(prefix="/flashcards", tags=["Flashcards"])


@router.get(
    "/due",
    response_model=list[FlashcardResponse],
    summary="Get flashcards due for review",
    description="Returns all flashcards due today across all topics for the authenticated user.",
)
async def get_due_flashcards(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Flashcard]:
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(Flashcard)
        .join(Topic)
        .join(Course)
        .where(
            Course.user_id == current_user.id,
            (Flashcard.next_review_at <= now) | (Flashcard.next_review_at.is_(None)),
        )
        .order_by(Flashcard.next_review_at.asc().nullsfirst())
    )
    return list(result.scalars().all())


@router.get(
    "/topic/{topic_id}",
    response_model=list[FlashcardResponse],
    summary="Get flashcards for a topic",
    description="Returns all flashcards linked to a specific topic.",
)
async def get_topic_flashcards(
    topic_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Flashcard]:
    # Verify ownership
    result = await db.execute(
        select(Topic).join(Course).where(
            Topic.id == topic_id,
            Course.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise NotFoundError("Topic", str(topic_id))

    result = await db.execute(
        select(Flashcard).where(Flashcard.topic_id == topic_id)
    )
    return list(result.scalars().all())


@router.post(
    "/",
    response_model=FlashcardResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a flashcard",
    description="Manually creates a new flashcard linked to a topic.",
)
async def create_flashcard(
    payload: FlashcardCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Flashcard:
    # Verify topic ownership
    result = await db.execute(
        select(Topic).join(Course).where(
            Topic.id == payload.topic_id,
            Course.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise NotFoundError("Topic", str(payload.topic_id))

    card = Flashcard(topic_id=payload.topic_id, front=payload.front, back=payload.back)
    db.add(card)
    await db.flush()
    await db.refresh(card)
    return card


@router.post(
    "/{card_id}/review",
    response_model=FlashcardResponse,
    summary="Submit a flashcard review",
    description="Records a recall rating (0–3) and updates SM-2 scheduling fields.",
)
async def review_flashcard(
    card_id: uuid.UUID,
    payload: FlashcardReview,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Flashcard:
    result = await db.execute(
        select(Flashcard)
        .join(Topic)
        .join(Course)
        .where(Flashcard.id == card_id, Course.user_id == current_user.id)
    )
    card = result.scalar_one_or_none()
    if not card:
        raise NotFoundError("Flashcard", str(card_id))

    new_ease, new_interval, next_review = apply_sm2(
        card.ease_factor, card.interval_days, payload.rating
    )
    card.ease_factor = new_ease
    card.interval_days = new_interval
    card.next_review_at = next_review

    await db.flush()
    await db.refresh(card)
    return card


@router.delete(
    "/{card_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a flashcard",
    description="Permanently deletes a flashcard.",
)
async def delete_flashcard(
    card_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    result = await db.execute(
        select(Flashcard)
        .join(Topic)
        .join(Course)
        .where(Flashcard.id == card_id, Course.user_id == current_user.id)
    )
    card = result.scalar_one_or_none()
    if not card:
        raise NotFoundError("Flashcard", str(card_id))
    await db.delete(card)
