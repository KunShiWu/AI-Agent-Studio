import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User

from app.core.auth_config import get_auth_settings

from app.core.security import (
    DUMMY_PASSWORD_HASH,
    hash_password,
    verify_password,
    create_access_token,
)

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
)


class InvalidCredentialsError(ValueError):
    pass


class AuthService:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def register(
        self,
        data: RegisterRequest,
    ) -> UserResponse:

        hashed_password = await asyncio.to_thread(
            hash_password,
            data.password.get_secret_value(),
        )

        user = User(
            username=data.username,
            display_name=data.display_name,
            password_hash=hashed_password,
            role="student",
            is_active=True,
        )

        self.session.add(user)

        await self.session.flush()
        await self.session.refresh(user)

        return UserResponse.model_validate(user)

    async def login(
        self,
        data: LoginRequest,
    ) -> TokenResponse:

        statement = select(User).where(
            User.username == data.username
        )

        result = await self.session.execute(
            statement
        )

        user = result.scalar_one_or_none()

        stored_hash = (
            user.password_hash
            if user is not None
            else DUMMY_PASSWORD_HASH
        )

        password_valid = await asyncio.to_thread(
            verify_password,
            data.password.get_secret_value(),
            stored_hash,
        )

        if (
            user is None
            or not password_valid
            or not user.is_active
        ):
            raise InvalidCredentialsError(
                "用户名或密码错误"
            )

        token = create_access_token(user.id)

        settings = get_auth_settings()

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=(
                settings.auth_access_token_minutes * 60
            ),
            user=UserResponse.model_validate(user),
        )