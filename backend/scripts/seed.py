"""Database seed script — populates Meridian with sample data for demos.

Run with: python scripts/seed.py (from the backend/ directory)
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path so we can import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.config import settings
from app.models.user import User
from app.models.course import Course, Topic
from app.models.flashcard import Flashcard
from app.core.auth import get_password_hash
from datetime import date, timedelta


async def seed():
    """Populate the database with sample data."""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        print("Seeding database...")

        # Create demo user
        user = User(
            email="demo@meridian.app",
            hashed_password=get_password_hash("demo123456"),
            full_name="Alex Rivera",
        )
        session.add(user)
        await session.flush()

        # Courses
        courses_data = [
            {
                "name": "Algorithms & Data Structures",
                "description": "Advanced algorithmic design and complexity analysis",
                "color": "#6366f1",
                "exam_date": date.today() + timedelta(days=14),
                "credit_hours": 4,
                "topics": [
                    ("Graph Algorithms", 5, 0.3),
                    ("Dynamic Programming", 5, 0.2),
                    ("Sorting & Searching", 3, 0.7),
                    ("Tree Structures", 4, 0.5),
                ],
            },
            {
                "name": "Operating Systems",
                "description": "Process management, memory, and file systems",
                "color": "#f59e0b",
                "exam_date": date.today() + timedelta(days=28),
                "credit_hours": 3,
                "topics": [
                    ("Process Scheduling", 4, 0.4),
                    ("Memory Management", 5, 0.1),
                    ("File Systems", 3, 0.6),
                    ("Concurrency & Deadlocks", 5, 0.2),
                ],
            },
            {
                "name": "Machine Learning",
                "description": "Statistical learning theory and model development",
                "color": "#10b981",
                "exam_date": date.today() + timedelta(days=42),
                "credit_hours": 3,
                "topics": [
                    ("Linear Regression", 2, 0.8),
                    ("Neural Networks", 5, 0.3),
                    ("Decision Trees", 3, 0.6),
                    ("Model Evaluation", 3, 0.5),
                ],
            },
        ]

        for course_data in courses_data:
            topics_data = course_data.pop("topics")
            course = Course(user_id=user.id, **course_data)
            session.add(course)
            await session.flush()

            for topic_title, difficulty, mastery in topics_data:
                topic = Topic(
                    course_id=course.id,
                    title=topic_title,
                    difficulty=difficulty,
                    mastery_level=mastery,
                )
                session.add(topic)
                await session.flush()

                # Add sample flashcards to first topic of each course
                if topic_title in ("Graph Algorithms", "Process Scheduling", "Linear Regression"):
                    cards = [
                        ("What is Dijkstra's algorithm used for?", "Finding shortest paths in weighted graphs"),
                        ("What is the time complexity of BFS?", "O(V + E) where V=vertices, E=edges"),
                    ] if "Graph" in topic_title else [
                        ("What is a process state?", "Running, Ready, Blocked, or Terminated"),
                        ("What is the difference between process and thread?", "Threads share memory; processes have separate address spaces"),
                    ] if "Process" in topic_title else [
                        ("What is the cost function in linear regression?", "Mean Squared Error (MSE): average of squared differences"),
                        ("What is gradient descent?", "Iterative optimization to minimize cost by following the negative gradient"),
                    ]

                    for front, back in cards:
                        session.add(Flashcard(topic_id=topic.id, front=front, back=back))

        await session.commit()
        print(f"✓ Created demo user: demo@meridian.app / demo123456")
        print(f"✓ Created 3 courses with topics and flashcards")
        print("Seed complete!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
