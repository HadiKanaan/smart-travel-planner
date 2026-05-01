"""Auth schemas validate security-sensitive payloads before business logic execution."""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Registration payload captures identity and password requirements at API boundary."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class LoginRequest(BaseModel):
    """Login payload keeps credential shape explicit and strongly typed."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthTokenResponse(BaseModel):
    """Token response model ensures clients receive a stable auth contract."""

    access_token: str
    token_type: str = "bearer"
