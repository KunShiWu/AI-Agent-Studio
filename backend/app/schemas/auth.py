from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    field_validator,
)


class LoginRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-z0-9_]+$",
    )

    password: SecretStr = Field(
        min_length=1,
        max_length=128,
    )

    @field_validator(
        "username",
        mode="before",
    )
    @classmethod
    def normalize_username(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value


class RegisterRequest(LoginRequest):

    display_name: str = Field(
        min_length=1,
        max_length=50,
    )

    password: SecretStr = Field(
        min_length=12,
        max_length=128,
    )

    @field_validator(
        "display_name",
        mode="before",
    )
    @classmethod
    def normalize_display_name(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value


class UserResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID

    username: str

    display_name: str

    role: Literal[
        "student",
        "teacher",
    ]

    is_active: bool


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int

    user: UserResponse