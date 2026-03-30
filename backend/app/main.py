"""Meridian FastAPI application entry point.

Configures the app, registers routers, adds CORS middleware,
and registers global exception handlers.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.routers import auth, courses, sessions, flashcards, schedule, ai


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager — runs startup/shutdown logic.

    Currently a placeholder for future background job initialization
    (APScheduler email reminders).
    """
    # Startup
    yield
    # Shutdown


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered study planner API — schedule generation, flashcards, and progress tracking.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS — allow frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://meridian.vercel.app",  # Update with your Vercel URL
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register global error handlers
register_exception_handlers(app)

# Mount routers
app.include_router(auth.router, prefix="/api")
app.include_router(courses.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(flashcards.router, prefix="/api")
app.include_router(schedule.router, prefix="/api")
app.include_router(ai.router, prefix="/api")


@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """Health check endpoint for deployment monitoring.

    Returns:
        Dict with status and app name.
    """
    return {"status": "ok", "app": settings.APP_NAME}
