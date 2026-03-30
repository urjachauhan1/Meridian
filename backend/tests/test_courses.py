"""Tests for course and topic CRUD endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_course(client: AsyncClient, auth_headers):
    """Test creating a new course."""
    response = await client.post(
        "/api/courses/",
        json={
            "name": "Calculus II",
            "description": "Integrals and series",
            "color": "#6366f1",
            "credit_hours": 4,
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Calculus II"
    assert data["credit_hours"] == 4
    assert data["topics"] == []


@pytest.mark.asyncio
async def test_list_courses(client: AsyncClient, auth_headers):
    """Test listing courses for authenticated user."""
    # Create a course first
    await client.post(
        "/api/courses/",
        json={"name": "Physics 101", "credit_hours": 3},
        headers=auth_headers,
    )
    response = await client.get("/api/courses/", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_and_get_topic(client: AsyncClient, auth_headers):
    """Test adding a topic to a course."""
    # Create course
    course_resp = await client.post(
        "/api/courses/",
        json={"name": "Data Structures", "credit_hours": 3},
        headers=auth_headers,
    )
    course_id = course_resp.json()["id"]

    # Add topic
    topic_resp = await client.post(
        f"/api/courses/{course_id}/topics",
        json={"title": "Binary Trees", "difficulty": 4},
        headers=auth_headers,
    )
    assert topic_resp.status_code == 201
    data = topic_resp.json()
    assert data["title"] == "Binary Trees"
    assert data["difficulty"] == 4
    assert data["mastery_level"] == 0.0


@pytest.mark.asyncio
async def test_delete_course(client: AsyncClient, auth_headers):
    """Test that deleting a course returns 204."""
    course_resp = await client.post(
        "/api/courses/",
        json={"name": "To Delete", "credit_hours": 1},
        headers=auth_headers,
    )
    course_id = course_resp.json()["id"]

    delete_resp = await client.delete(f"/api/courses/{course_id}", headers=auth_headers)
    assert delete_resp.status_code == 204


@pytest.mark.asyncio
async def test_unauthorized_course_access(client: AsyncClient):
    """Test that unauthenticated course access returns 403."""
    response = await client.get("/api/courses/")
    assert response.status_code in (401, 403)
