"""Tests for study session and flashcard endpoints."""

import pytest
from datetime import datetime, timezone
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_start_and_end_session(client: AsyncClient, auth_headers):
    """Test starting and ending a study session."""
    # Create course and topic first
    course_resp = await client.post(
        "/api/courses/",
        json={"name": "Test Course", "credit_hours": 3},
        headers=auth_headers,
    )
    course_id = course_resp.json()["id"]

    topic_resp = await client.post(
        f"/api/courses/{course_id}/topics",
        json={"title": "Test Topic", "difficulty": 2},
        headers=auth_headers,
    )
    topic_id = topic_resp.json()["id"]

    # Start session
    start_time = datetime.now(timezone.utc)
    session_resp = await client.post(
        "/api/sessions/",
        json={"topic_id": topic_id, "started_at": start_time.isoformat()},
        headers=auth_headers,
    )
    assert session_resp.status_code == 201
    session_id = session_resp.json()["id"]

    # End session
    from datetime import timedelta
    end_time = start_time + timedelta(minutes=45)
    end_resp = await client.patch(
        f"/api/sessions/{session_id}/end",
        json={
            "ended_at": end_time.isoformat(),
            "mood": "focused",
            "notes": "Covered binary search trees",
        },
        headers=auth_headers,
    )
    assert end_resp.status_code == 200
    data = end_resp.json()
    assert data["duration_minutes"] == 45
    assert data["mood"] == "focused"


@pytest.mark.asyncio
async def test_flashcard_review_sm2(client: AsyncClient, auth_headers):
    """Test that reviewing a flashcard updates SM-2 fields."""
    # Create course, topic, flashcard
    course_resp = await client.post(
        "/api/courses/",
        json={"name": "Test Course 2", "credit_hours": 3},
        headers=auth_headers,
    )
    course_id = course_resp.json()["id"]

    topic_resp = await client.post(
        f"/api/courses/{course_id}/topics",
        json={"title": "Test Topic 2", "difficulty": 2},
        headers=auth_headers,
    )
    topic_id = topic_resp.json()["id"]

    card_resp = await client.post(
        "/api/flashcards/",
        json={"topic_id": topic_id, "front": "What is O(n)?", "back": "Linear time complexity"},
        headers=auth_headers,
    )
    assert card_resp.status_code == 201
    card_id = card_resp.json()["id"]

    # Review with "Good" rating (2)
    review_resp = await client.post(
        f"/api/flashcards/{card_id}/review",
        json={"rating": 2},
        headers=auth_headers,
    )
    assert review_resp.status_code == 200
    data = review_resp.json()
    assert data["next_review_at"] is not None
    # After first good review, interval should be 6 days
    assert data["interval_days"] == 6
