from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models import User

from app.core.auth_config import (
    get_auth_settings,
)

from app.dependencies.auth import (
    get_current_user,
)

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
)

from app.services.auth_service import (
    AuthService,
    InvalidCredentialsError,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["auth"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(

    data: RegisterRequest,

    session: Annotated[
        AsyncSession,
        Depends(get_session),
    ],

) -> UserResponse:

    settings = get_auth_settings()

    if not settings.auth_allow_registration:

        raise HTTPException(
            status_code=403,
            detail="当前未开放账号注册",
        )

    service = AuthService(session)

    try:

        user = await service.register(data)

        await session.commit()

        return user

    except IntegrityError as exc:

        await session.rollback()

        raise HTTPException(
            status_code=409,
            detail="用户名已存在或无法注册",
        ) from exc


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(

    data: LoginRequest,

    response: Response,

    session: Annotated[
        AsyncSession,
        Depends(get_session),
    ],

) -> TokenResponse:

    service = AuthService(session)

    try:

        result = await service.login(data)

        response.headers["Cache-Control"] = (
            "no-store"
        )

        return result

    except InvalidCredentialsError as exc:

        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={
                "WWW-Authenticate": "Bearer"
            },
        ) from exc


@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_me(

    response: Response,

    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],

) -> UserResponse:

    response.headers["Cache-Control"] = "no-store"

    return UserResponse.model_validate(
        current_user
    )