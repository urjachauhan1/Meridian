"""AI service — OpenAI GPT-4o integration for schedule and flashcard generation.

All prompts are defined as module-level constants for easy iteration and testing.
JSON responses from GPT are validated before use — never trusted blindly.
"""

import json
import logging
from typing import Any

from openai import AsyncOpenAI, APIError, RateLimitError

from app.config import settings
from app.core.exceptions import AIServiceError

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Prompt constants
# ──────────────────────────────────────────────────────────────────────────────

SCHEDULE_SYSTEM_PROMPT = """You are an expert academic coach and study planner.
Your job is to create highly personalized, realistic weekly study schedules for students.
Always respond with valid JSON only — no markdown, no explanation outside the JSON.
Prioritize topics by: exam proximity (nearest exam first), difficulty (harder topics more time), and current mastery (lower mastery = more time needed).
Break study time into focused blocks of 30–90 minutes. Include short review sessions for topics already studied."""

SCHEDULE_USER_PROMPT_TEMPLATE = """Create a weekly study schedule for a student with the following information:

COURSES AND TOPICS:
{courses_json}

AVAILABLE STUDY HOURS:
{hours_json}

WEEK START DATE: {week_start}

Return a JSON object with this exact structure:
{{
  "week_start": "<YYYY-MM-DD>",
  "total_hours": <number>,
  "days": [
    {{
      "date": "<YYYY-MM-DD>",
      "day_name": "<DayName>",
      "total_minutes": <number>,
      "sessions": [
        {{
          "topic_id": "<uuid>",
          "topic_name": "<string>",
          "course_name": "<string>",
          "duration_minutes": <number>,
          "focus_type": "new_material | review | practice | exam_prep",
          "reasoning": "<brief explanation why this topic/duration was chosen>"
        }}
      ]
    }}
  ],
  "overall_reasoning": "<brief explanation of the overall prioritization strategy>"
}}

Only include days where available_hours > 0. Sessions must not exceed available hours for that day."""

FLASHCARD_SYSTEM_PROMPT = """You are an expert educator specializing in active recall and spaced repetition learning.
Extract key concepts from study notes and create concise, effective flashcards.
Always respond with valid JSON only — no markdown, no explanation outside the JSON.
Good flashcards: one concept per card, clear question, complete but concise answer."""

FLASHCARD_USER_PROMPT_TEMPLATE = """Create up to {max_cards} flashcards from the following study notes.
Focus on key definitions, formulas, concepts, processes, and facts worth memorizing.

STUDY NOTES:
{notes}

Return a JSON object with this exact structure:
{{
  "flashcards": [
    {{
      "front": "<question or prompt>",
      "back": "<answer or explanation>"
    }}
  ],
  "topic_summary": "<one sentence summary of what these notes cover>"
}}"""

# ──────────────────────────────────────────────────────────────────────────────
# AI Service
# ──────────────────────────────────────────────────────────────────────────────


class AIService:
    """Wraps OpenAI API calls for schedule and flashcard generation.

    Uses async client for compatibility with FastAPI's async event loop.
    Handles rate limits, API errors, and JSON parsing failures gracefully.
    """

    def __init__(self):
        """Initialize the async OpenAI client."""
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"

    async def _call_gpt(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Make a GPT-4o API call and parse the JSON response.

        Args:
            system_prompt: System-level instruction for GPT.
            user_prompt: User message with task-specific data.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            AIServiceError: On API errors, rate limits, or invalid JSON.
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.3,  # Low temperature for structured, consistent output
                timeout=60.0,
            )
            raw = response.choices[0].message.content
            if not raw:
                raise AIServiceError("GPT returned an empty response")
            return json.loads(raw)
        except RateLimitError:
            raise AIServiceError("OpenAI rate limit exceeded — please try again in a moment")
        except APIError as e:
            logger.error("OpenAI API error: %s", e)
            raise AIServiceError(f"OpenAI API error: {e.message}")
        except json.JSONDecodeError as e:
            logger.error("Failed to parse GPT JSON response: %s", e)
            raise AIServiceError("AI returned malformed JSON — please try again")

    async def generate_schedule(
        self,
        courses_data: list[dict],
        available_hours: dict[str, float],
        week_start: str,
    ) -> dict[str, Any]:
        """Generate a personalized weekly study schedule using GPT-4o.

        Args:
            courses_data: List of course dicts with topics, difficulty, exam dates.
            available_hours: Dict mapping day names to available study hours.
            week_start: ISO date string for the Monday of the target week.

        Returns:
            Structured weekly plan dict matching the Schedule.plan JSONB schema.

        Raises:
            AIServiceError: If the AI call fails or returns invalid data.
        """
        user_prompt = SCHEDULE_USER_PROMPT_TEMPLATE.format(
            courses_json=json.dumps(courses_data, indent=2, default=str),
            hours_json=json.dumps(available_hours, indent=2),
            week_start=week_start,
        )
        result = await self._call_gpt(SCHEDULE_SYSTEM_PROMPT, user_prompt)

        # Validate required fields
        if "days" not in result or "week_start" not in result:
            raise AIServiceError("AI schedule response missing required fields")

        return result

    async def generate_flashcards(
        self, notes: str, max_cards: int = 15
    ) -> tuple[list[dict[str, str]], str]:
        """Generate flashcards from raw study notes using GPT-4o.

        Args:
            notes: Raw text study notes provided by the user.
            max_cards: Maximum number of flashcards to generate.

        Returns:
            Tuple of (list of {front, back} dicts, topic_summary string).

        Raises:
            AIServiceError: If the AI call fails or returns invalid data.
        """
        user_prompt = FLASHCARD_USER_PROMPT_TEMPLATE.format(
            notes=notes,
            max_cards=max_cards,
        )
        result = await self._call_gpt(FLASHCARD_SYSTEM_PROMPT, user_prompt)

        if "flashcards" not in result or not isinstance(result["flashcards"], list):
            raise AIServiceError("AI flashcard response missing 'flashcards' array")

        # Validate each card has front and back
        valid_cards = []
        for card in result["flashcards"]:
            if isinstance(card, dict) and "front" in card and "back" in card:
                valid_cards.append({"front": str(card["front"]), "back": str(card["back"])})

        summary = result.get("topic_summary", "")
        return valid_cards, summary


# Module-level singleton
ai_service = AIService()
