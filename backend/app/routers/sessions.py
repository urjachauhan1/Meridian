"""Study Sessions router — track and log study time."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError
from app.database import get_db
from app.models.session import StudySession
from app.models.user import User
from app.schemas.session import SessionCreate, SessionEnd, SessionResponse

router = APIRouter(prefix="/sessions", tags=["Study Sessions"])


@router.get(
    "/",
    response_model=list[SessionResponse],
    summary="List study sessions",
    description="Returns the user's study sessions, ordered by start time descending.",
)
async def list_sessions(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[StudySession]:
    result = await db.execute(
        select(StudySession)
        .where(StudySession.user_id == current_user.id)
        .order_by(StudySession.started_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


@router.post(
    "/",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Start a study session",
    description="Logs the start of a new study session for a given topic.",
)
async def start_session(
    payload: SessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StudySession:
    session = StudySession(
        user_id=current_user.id,
        topic_id=payload.topic_id,
        started_at=payload.started_at,
    )
    db.add(session)
    await db.flush()
    await db.refresh(session)
    return session


@router.patch(
    "/{session_id}/end",
    response_model=SessionResponse,
    summary="End a study session",
    description="Marks a session as complete with end time, mood, and optional notes.",
)
async def end_session(
    session_id: uuid.UUID,
    payload: SessionEnd,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StudySession:
    result = await db.execute(select(StudySession).where(StudySession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("StudySession", str(session_id))
    if session.user_id != current_user.id:
        raise ForbiddenError()

    session.ended_at = payload.ended_at
    session.notes = payload.notes
    session.mood = payload.mood

    # Compute duration in minutes
    delta = payload.ended_at - session.started_at
    session.duration_minutes = max(0, int(delta.total_seconds() / 60))

    await db.flush()
    await db.refresh(session)
    return session


@router.get(
    "/stats",
    summary="Get study statistics",
    description="Returns aggregated study stats for the current week.",
)
async def get_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Return weekly study statistics for the dashboard.

    Args:
        db: Async database session.
        current_user: Authenticated user.

    Returns:
        Dict with total_minutes_this_week and session_count.
    """
    from datetime import timedelta

    now = datetime.now(timezone.utc)
    week_start = now - timedelta(days=now.weekday())
    week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

    result = await db.execute(
        select(
            func.coalesce(func.sum(StudySession.duration_minutes), 0).label("total_minutes"),
            func.count(StudySession.id).label("session_count"),
        ).where(
            StudySession.user_id == current_user.id,
            StudySession.started_at >= week_start,
            StudySession.ended_at.is_not(None),
        )
    )
    row = result.one()
    return {
        "total_minutes_this_week": int(row.total_minutes),
        "session_count": int(row.session_count),
    }
