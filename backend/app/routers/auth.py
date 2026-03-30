"""Authentication router — register, login, and current user endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import create_access_token, get_password_hash, verify_password
from app.core.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.user import LoginRequest, Token, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Creates a new user account with a hashed password. Returns the created user profile.",
)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> User:
    """Register a new Meridian user.

    Args:
        payload: Registration data including email, password, and full name.
        db: Async database session.

    Returns:
        The newly created user.

    Raises:
        HTTPException 409: If the email is already registered.
    """
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


@router.post(
    "/login",
    response_model=Token,
    summary="Login and obtain JWT",
    description="Authenticates a user with email and password and returns a JWT access token.",
)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> dict:
    """Authenticate a user and return a JWT access token.

    Args:
        payload: Login credentials.
        db: Async database session.

    Returns:
        JWT access token dict.

    Raises:
        HTTPException 401: If credentials are incorrect.
    """
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer"}


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Returns the profile of the currently authenticated user.",
)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    """Return the currently authenticated user's profile.

    Args:
        current_user: Injected by the auth dependency.

    Returns:
        Current user profile.
    """
    return current_user
