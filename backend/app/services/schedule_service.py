"""Schedule service — builds course context data for AI schedule generation."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.course import Course
from app.models.user import User


async def build_courses_context(user: User, db: AsyncSession) -> list[dict]:
    """Build a structured representation of the user's courses for AI prompting.

    Fetches all courses with their topics and formats them as a list of dicts
    suitable for injection into the GPT schedule generation prompt.

    Args:
        user: The authenticated user.
        db: Async database session.

    Returns:
        List of course dicts with nested topic information.
    """
    result = await db.execute(
        select(Course)
        .where(Course.user_id == user.id)
        .options(selectinload(Course.topics))
        .order_by(Course.exam_date.asc().nullslast())
    )
    courses = result.scalars().all()

    courses_data = []
    for course in courses:
        topics_data = [
            {
                "id": str(topic.id),
                "title": topic.title,
                "difficulty": topic.difficulty,
                "mastery_level": topic.mastery_level,
                "is_complete": topic.is_complete,
            }
            for topic in course.topics
            if not topic.is_complete  # Skip already completed topics
        ]

        courses_data.append(
            {
                "id": str(course.id),
                "name": course.name,
                "exam_date": str(course.exam_date) if course.exam_date else None,
                "credit_hours": course.credit_hours,
                "topics": topics_data,
            }
        )

    return courses_data
