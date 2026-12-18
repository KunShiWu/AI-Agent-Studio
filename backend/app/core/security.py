import secrets

from datetime import (
    datetime,
    timedelta,
    timezone,
)

from uuid import UUID

import jwt

from pwdlib import PasswordHash

from app.core.auth_config import (
    get_auth_settings,
)


JWT_ALGORITHM = "HS256"

JWT_ISSUER = "ai-agent-studio"

JWT_AUDIENCE = "studio-users"


password_hasher = PasswordHash.recommended()


DUMMY_PASSWORD_HASH = password_hasher.hash(
    secrets.token_urlsafe(32)
)


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:

    try:

        return password_hasher.verify(
            password,
            hashed_password,
        )

    except Exception:

        return False


def create_access_token(user_id: UUID) -> str:

    settings = get_auth_settings()

    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        minutes=settings.auth_access_token_minutes
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expire,
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.auth_jwt_secret.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> UUID:

    settings = get_auth_settings()

    payload = jwt.decode(
        token,
        settings.auth_jwt_secret.get_secret_value(),
        algorithms=[JWT_ALGORITHM],
        issuer=JWT_ISSUER,
        audience=JWT_AUDIENCE,
        options={
            "require": [
                "sub",
                "iat",
                "exp",
                "iss",
                "aud",
                "type",
            ],
        },
    )

    if payload["type"] != "access":
        raise jwt.InvalidTokenError(
            "无效的令牌类型"
        )

    return UUID(payload["sub"])