"""Flashcard service — SM-2 spaced repetition algorithm implementation.

The SM-2 algorithm schedules flashcard reviews based on recall quality,
increasing intervals for well-remembered cards and resetting poor ones.
"""

import math
from datetime import datetime, timedelta, timezone


def apply_sm2(
    ease_factor: float,
    interval_days: int,
    rating: int,
) -> tuple[float, int, datetime]:
    """Apply the SM-2 spaced repetition algorithm to a flashcard review.

    The SM-2 algorithm updates three values after each review:
    - ease_factor: Controls how quickly intervals grow. Min 1.3, starts at 2.5.
    - interval_days: Days until next review.
    - next_review_at: Absolute datetime of the next due review.

    Rating scale (0–3):
    - 0 (Again): Complete failure — reset to interval 1
    - 1 (Hard): Correct but very difficult — minimal interval growth
    - 2 (Good): Correct with some effort — normal interval growth
    - 3 (Easy): Perfect recall — accelerated interval growth

    Args:
        ease_factor: Current ease factor (float, typically 1.3–4.0).
        interval_days: Current interval in days.
        rating: User's recall rating 0–3.

    Returns:
        Tuple of (new_ease_factor, new_interval_days, next_review_at).
    """
    # Update ease factor based on rating
    # SM-2 formula: EF' = EF + (0.1 - (3-q) * (0.08 + (3-q) * 0.02))
    q = rating  # quality of response
    new_ease = ease_factor + (0.1 - (3 - q) * (0.08 + (3 - q) * 0.02))
    new_ease = max(1.3, new_ease)  # Minimum ease factor

    # Update interval based on rating
    if rating == 0:
        # Failed — reset to beginning
        new_interval = 1
    elif rating == 1:
        # Hard but correct — small increase
        new_interval = max(1, math.ceil(interval_days * 1.2))
    elif interval_days == 1:
        # First successful review
        new_interval = 6
    elif interval_days == 6:
        # Second successful review
        new_interval = 6
    else:
        # Subsequent reviews — multiply by ease factor
        new_interval = math.ceil(interval_days * new_ease)

    next_review = datetime.now(timezone.utc) + timedelta(days=new_interval)

    return new_ease, new_interval, next_review
