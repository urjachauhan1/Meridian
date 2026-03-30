"""Tests for AI service endpoints (mocked OpenAI calls)."""

import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_generate_flashcards_mocked(client: AsyncClient, auth_headers):
    """Test AI flashcard generation with a mocked OpenAI response."""
    # Create course and topic
    course_resp = await client.post(
        "/api/courses/",
        json={"name": "Biology 101", "credit_hours": 3},
        headers=auth_headers,
    )
    course_id = course_resp.json()["id"]

    topic_resp = await client.post(
        f"/api/courses/{course_id}/topics",
        json={"title": "Cell Biology", "difficulty": 3},
        headers=auth_headers,
    )
    topic_id = topic_resp.json()["id"]

    mock_result = (
        [
            {"front": "What is a mitochondria?", "back": "The powerhouse of the cell"},
            {"front": "What is ATP?", "back": "Adenosine triphosphate — cellular energy currency"},
        ],
        "Notes cover basic cell biology concepts",
    )

    with patch(
        "app.routers.ai.ai_service.generate_flashcards",
        new_callable=AsyncMock,
        return_value=mock_result,
    ):
        response = await client.post(
            "/api/ai/generate-flashcards",
            json={
                "topic_id": topic_id,
                "notes": "Mitochondria produce ATP through cellular respiration...",
                "max_cards": 5,
            },
            headers=auth_headers,
        )

    assert response.status_code == 201
    cards = response.json()
    assert len(cards) == 2
    assert cards[0]["front"] == "What is a mitochondria?"
