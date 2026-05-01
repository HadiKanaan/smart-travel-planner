"""Auth routes provide registration and login boundaries for user-scoped planner access."""

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.dependencies import get_runtime_settings, get_session
from app.models.user import User
from app.schemas.auth import AuthTokenResponse, LoginRequest, RegisterRequest

router = APIRouter(tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/auth/register", response_model=AuthTokenResponse)
async def register(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_runtime_settings),
) -> AuthTokenResponse:
    """Create users with hashed passwords so future agent runs can be scoped securely."""

    existing = await session.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        email=payload.email,
        password_hash=pwd_context.hash(payload.password),
        full_name=payload.full_name,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    token = jwt.encode({"sub": str(user.id)}, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return AuthTokenResponse(access_token=token)


@router.post("/auth/login", response_model=AuthTokenResponse)
async def login(
    payload: LoginRequest,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_runtime_settings),
) -> AuthTokenResponse:
    """Authenticate users and issue JWTs that gate protected planner operations."""

    user = await session.scalar(select(User).where(User.email == payload.email))
    if user is None or not pwd_context.verify(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = jwt.encode({"sub": str(user.id)}, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return AuthTokenResponse(access_token=token)
