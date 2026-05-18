from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field, field_validator

USERNAME_PATTERN = r"^[a-zA-Z0-9_]+$"
ALLOWED_ROLES = {"USER", "ADMIN"}


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=20, pattern=USERNAME_PATTERN)
    password: str = Field(min_length=6, max_length=128)
    email: EmailStr
    age: int = Field(ge=13)
    display_name: str = Field(min_length=1, max_length=50)
    role: str = "USER"

    @field_validator("display_name")
    @classmethod
    def _display_name_non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("display_name must not be blank")
        return value

    @field_validator("role")
    @classmethod
    def _role_allowed(cls, value: str) -> str:
        if value not in ALLOWED_ROLES:
            raise ValueError(f"role must be one of {sorted(ALLOWED_ROLES)}")
        return value


class UserUpdate(BaseModel):
    """Validation contract for partial user updates.

    Mirrors UserCreate field-by-field with each field optional so a PATCH can
    supply any subset. Same constraints, same error surface.
    """

    username: str | None = Field(default=None, min_length=3, max_length=20, pattern=USERNAME_PATTERN)
    email: EmailStr | None = None
    age: int | None = Field(default=None, ge=13)
    display_name: str | None = Field(default=None, min_length=1, max_length=50)

    @field_validator("display_name")
    @classmethod
    def _display_name_non_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if not value.strip():
            raise ValueError("display_name must not be blank")
        return value
