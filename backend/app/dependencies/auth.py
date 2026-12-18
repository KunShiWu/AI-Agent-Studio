from typing import Annotated
from app.db.session import AsyncSessionLocal
import jwt

from fastapi import (
    Depends,
    HTTPException,
    status,
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models import User

from app.core.security import (
    decode_access_token,
)


bearer_scheme = HTTPBearer(
    auto_error=False
)


async def get_current_user(

    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],

    session: Annotated[
        AsyncSession,
        Depends(get_session),
    ],

) -> User:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="登录已失效或尚未登录",
        headers={
            "WWW-Authenticate": "Bearer"
        },
    )

    if credentials is None:
        raise unauthorized

    try:

        user_id = decode_access_token(
            credentials.credentials
        )

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
    ) as exc:

        raise unauthorized from exc

    user = await session.get(
        User,
        user_id,
    )

    if user is None or not user.is_active:
        raise unauthorized

    return user


async def get_current_teacher(

    user: Annotated[
        User,
        Depends(get_current_user),
    ],

) -> User:

    if user.role != "teacher":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要教师权限",
        )

    return user
async def require_authenticated_request(

    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],

) -> None:

    async with AsyncSessionLocal() as session:

        await get_current_user(
            credentials=credentials,
            session=session,
        )