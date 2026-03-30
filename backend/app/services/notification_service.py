"""Notification service — email reminders via SendGrid."""

import logging
from datetime import datetime, timedelta, timezone

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from app.config import settings

logger = logging.getLogger(__name__)


async def send_daily_reminder(
    to_email: str,
    user_name: str,
    due_cards_count: int,
    upcoming_exams: list[dict],
) -> bool:
    """Send a daily study reminder email via SendGrid.

    Args:
        to_email: Recipient email address.
        user_name: User's display name for personalization.
        due_cards_count: Number of flashcards due for review today.
        upcoming_exams: List of {course_name, exam_date, days_until} dicts.

    Returns:
        True if email sent successfully, False on error.
    """
    if not settings.SENDGRID_API_KEY:
        logger.warning("SendGrid API key not configured — skipping email")
        return False

    exam_lines = ""
    if upcoming_exams:
        exam_lines = "\n".join(
            f"  • {e['course_name']}: {e['days_until']} days away ({e['exam_date']})"
            for e in upcoming_exams
        )
        exam_lines = f"\n\nUpcoming exams:\n{exam_lines}"

    body = f"""Hi {user_name},

Here's your Meridian daily study summary:

📚 Flashcards due today: {due_cards_count}{exam_lines}

Keep up the momentum — consistency is the key to mastery.

Study well,
The Meridian Team
"""

    message = Mail(
        from_email=settings.FROM_EMAIL,
        to_emails=to_email,
        subject="Your Meridian Study Reminder",
        plain_text_content=body,
    )

    try:
        sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
        sg.send(message)
        return True
    except Exception as e:
        logger.error("Failed to send email to %s: %s", to_email, e)
        return False
