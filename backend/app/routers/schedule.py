"""Schedule router — AI-generated weekly study schedules."""

from fastapi import APIRouter, Depends, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.database import get_db
from app.models.schedule import Schedule
from app.models.user import User
from app.schemas.schedule import GenerateScheduleRequest, ScheduleResponse
from app.services.ai_service import ai_service
from app.services.schedule_service import build_courses_context

router = APIRouter(prefix="/schedule", tags=["Schedule"])


@router.post(
    "/generate",
    response_model=ScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate AI study schedule",
    description="Uses GPT-4o to analyze the user's courses, topics, difficulty, and available hours to produce a personalized weekly study plan stored in the database.",
)
async def generate_schedule(
    payload: GenerateScheduleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Schedule:
    """Generate and store an AI-powered weekly study schedule.

    Args:
        payload: Available hours per day and target week start date.
        db: Async database session.
        current_user: Authenticated user.

    Returns:
        The newly created and activated Schedule.
    """
    # Build course context for the AI
    courses_data = await build_courses_context(current_user, db)

    # Generate schedule via GPT-4o
    plan = await ai_service.generate_schedule(
        courses_data=courses_data,
        available_hours=payload.available_hours_per_day,
        week_start=payload.week_start_date,
    )

    # Deactivate previous schedules
    await db.execute(
        update(Schedule)
        .where(Schedule.user_id == current_user.id, Schedule.is_active == True)
        .values(is_active=False)
    )

    # Save new schedule
    schedule = Schedule(user_id=current_user.id, plan=plan, is_active=True)
    db.add(schedule)
    await db.flush()
    await db.refresh(schedule)
    return schedule


@router.get(
    "/active",
    response_model=ScheduleResponse | None,
    summary="Get active schedule",
    description="Returns the user's currently active study schedule, if any.",
)
async def get_active_schedule(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Schedule | None:
    result = await db.execute(
        select(Schedule).where(
            Schedule.user_id == current_user.id,
            Schedule.is_active == True,
        )
    )
    return result.scalar_one_or_none()


@router.get(
    "/",
    response_model=list[ScheduleResponse],
    summary="List all schedules",
    description="Returns schedule history for the authenticated user.",
)
async def list_schedules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Schedule]:
    result = await db.execute(
        select(Schedule)
        .where(Schedule.user_id == current_user.id)
        .order_by(Schedule.generated_at.desc())
    )
    return list(result.scalars().all())
