"""AI router — flashcard generation from notes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.course import Course, Topic
from app.models.flashcard import Flashcard
from app.models.user import User
from app.schemas.flashcard import FlashcardResponse, GenerateFlashcardsRequest
from app.services.ai_service import ai_service

from sqlalchemy import select

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post(
    "/generate-flashcards",
    response_model=list[FlashcardResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Generate flashcards from notes",
    description="Uses GPT-4o to extract key concepts from raw study notes and creates flashcards linked to the specified topic.",
)
async def generate_flashcards(
    payload: GenerateFlashcardsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Flashcard]:
    """Generate AI flashcards from raw notes and save them to the database.

    Args:
        payload: topic_id, notes text, and optional max_cards limit.
        db: Async database session.
        current_user: Authenticated user.

    Returns:
        List of created Flashcard objects.
    """
    # Verify topic ownership
    result = await db.execute(
        select(Topic).join(Course).where(
            Topic.id == payload.topic_id,
            Course.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise NotFoundError("Topic", str(payload.topic_id))

    # Generate flashcards via GPT-4o
    card_data, _ = await ai_service.generate_flashcards(
        notes=payload.notes,
        max_cards=payload.max_cards,
    )

    # Persist all generated cards
    cards = [
        Flashcard(topic_id=payload.topic_id, front=c["front"], back=c["back"])
        for c in card_data
    ]
    db.add_all(cards)
    await db.flush()
    for card in cards:
        await db.refresh(card)

    return cards
