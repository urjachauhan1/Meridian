"""Courses and Topics router — CRUD endpoints for academic courses and topics."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError
from app.database import get_db
from app.models.course import Course, Topic
from app.models.user import User
from app.schemas.course import (
    CourseCreate,
    CourseResponse,
    CourseUpdate,
    TopicCreate,
    TopicResponse,
    TopicUpdate,
)

router = APIRouter(prefix="/courses", tags=["Courses"])


# ─────────────────────────────────────────────────────────────
# Course CRUD
# ─────────────────────────────────────────────────────────────


@router.get(
    "/",
    response_model=list[CourseResponse],
    summary="List all courses",
    description="Returns all courses (with nested topics) for the authenticated user.",
)
async def list_courses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Course]:
    result = await db.execute(
        select(Course)
        .where(Course.user_id == current_user.id)
        .options(selectinload(Course.topics))
        .order_by(Course.created_at.desc())
    )
    return list(result.scalars().all())


@router.post(
    "/",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a course",
    description="Creates a new course for the authenticated user.",
)
async def create_course(
    payload: CourseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Course:
    course = Course(user_id=current_user.id, **payload.model_dump())
    db.add(course)
    await db.flush()
    await db.refresh(course, ["topics"])
    return course


@router.get(
    "/{course_id}",
    response_model=CourseResponse,
    summary="Get a course",
    description="Returns a single course with all its topics.",
)
async def get_course(
    course_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Course:
    result = await db.execute(
        select(Course)
        .where(Course.id == course_id)
        .options(selectinload(Course.topics))
    )
    course = result.scalar_one_or_none()
    if not course:
        raise NotFoundError("Course", str(course_id))
    if course.user_id != current_user.id:
        raise ForbiddenError()
    return course


@router.patch(
    "/{course_id}",
    response_model=CourseResponse,
    summary="Update a course",
    description="Partially updates a course's properties.",
)
async def update_course(
    course_id: uuid.UUID,
    payload: CourseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Course:
    result = await db.execute(
        select(Course).where(Course.id == course_id).options(selectinload(Course.topics))
    )
    course = result.scalar_one_or_none()
    if not course:
        raise NotFoundError("Course", str(course_id))
    if course.user_id != current_user.id:
        raise ForbiddenError()

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(course, field, value)

    await db.flush()
    await db.refresh(course)
    return course


@router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a course",
    description="Deletes a course and all associated topics, sessions, and flashcards.",
)
async def delete_course(
    course_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise NotFoundError("Course", str(course_id))
    if course.user_id != current_user.id:
        raise ForbiddenError()
    await db.delete(course)


# ─────────────────────────────────────────────────────────────
# Topic CRUD (nested under courses)
# ─────────────────────────────────────────────────────────────


@router.post(
    "/{course_id}/topics",
    response_model=TopicResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a topic to a course",
    description="Creates a new topic within the specified course.",
)
async def create_topic(
    course_id: uuid.UUID,
    payload: TopicCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Topic:
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise NotFoundError("Course", str(course_id))
    if course.user_id != current_user.id:
        raise ForbiddenError()

    topic = Topic(course_id=course_id, **payload.model_dump())
    db.add(topic)
    await db.flush()
    await db.refresh(topic)
    return topic


@router.patch(
    "/{course_id}/topics/{topic_id}",
    response_model=TopicResponse,
    summary="Update a topic",
    description="Partially updates a topic's properties including mastery and completion status.",
)
async def update_topic(
    course_id: uuid.UUID,
    topic_id: uuid.UUID,
    payload: TopicUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Topic:
    result = await db.execute(
        select(Topic).join(Course).where(
            Topic.id == topic_id,
            Topic.course_id == course_id,
            Course.user_id == current_user.id,
        )
    )
    topic = result.scalar_one_or_none()
    if not topic:
        raise NotFoundError("Topic", str(topic_id))

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(topic, field, value)

    await db.flush()
    await db.refresh(topic)
    return topic


@router.delete(
    "/{course_id}/topics/{topic_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a topic",
    description="Deletes a topic and all its flashcards and sessions.",
)
async def delete_topic(
    course_id: uuid.UUID,
    topic_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    result = await db.execute(
        select(Topic).join(Course).where(
            Topic.id == topic_id,
            Topic.course_id == course_id,
            Course.user_id == current_user.id,
        )
    )
    topic = result.scalar_one_or_none()
    if not topic:
        raise NotFoundError("Topic", str(topic_id))
    await db.delete(topic)
