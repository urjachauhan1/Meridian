"""Custom application exceptions and global exception handlers."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class MeridianError(Exception):
    """Base exception for Meridian application errors."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(MeridianError):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str, id: str):
        super().__init__(f"{resource} with id '{id}' not found", status_code=404)


class ForbiddenError(MeridianError):
    """Raised when a user attempts to access another user's resource."""

    def __init__(self):
        super().__init__("You do not have permission to access this resource", status_code=403)


class AIServiceError(MeridianError):
    """Raised when the OpenAI API call fails or returns invalid data."""

    def __init__(self, detail: str):
        super().__init__(f"AI service error: {detail}", status_code=503)


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(MeridianError)
    async def meridian_error_handler(request: Request, exc: MeridianError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )
