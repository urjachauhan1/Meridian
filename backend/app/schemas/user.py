"""Pydantic schemas for User endpoints.

Separates internal model representation from API contracts.
Passwords are never returned in responses.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Request body for user registration."""

    email: EmailStr = Field(description="User's email address — must be unique")
    password: str = Field(min_length=8, description="Password — minimum 8 characters")
    full_name: str = Field(min_length=1, max_length=255, description="User's display name")


class UserUpdate(BaseModel):
    """Request body for updating user profile."""

    full_name: str | None = Field(None, description="Updated display name")
    email_reminders_enabled: bool | None = Field(
        None, description="Toggle daily email reminders"
    )


class UserResponse(BaseModel):
    """User data returned in API responses — never includes password."""

    id: uuid.UUID = Field(description="Unique user identifier")
    email: str = Field(description="User's email address")
    full_name: str = Field(description="User's display name")
    email_reminders_enabled: bool = Field(description="Whether email reminders are enabled")
    created_at: datetime = Field(description="Account creation timestamp")

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWT token response after successful authentication."""

    access_token: str = Field(description="JWT bearer token")
    token_type: str = Field(default="bearer", description="Token type — always 'bearer'")


class LoginRequest(BaseModel):
    """Request body for user login."""

    email: EmailStr = Field(description="Registered email address")
    password: str = Field(description="Account password")
