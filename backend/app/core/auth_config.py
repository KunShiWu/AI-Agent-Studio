from functools import lru_cache
from pathlib import Path

from pydantic import (
    Field,
    SecretStr,
    field_validator,
)

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


BASE_DIR = Path(__file__).resolve().parents[2]


class AuthSettings(BaseSettings):

    auth_jwt_secret: SecretStr

    auth_access_token_minutes: int = Field(
        default=60,
        ge=5,
        le=480,
    )

    auth_allow_registration: bool = False

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("auth_jwt_secret")
    @classmethod
    def validate_secret(
        cls,
        value: SecretStr,
    ) -> SecretStr:

        if len(value.get_secret_value().encode()) < 32:
            raise ValueError(
                "JWT 密钥长度至少需要 32 字节"
            )

        return value


@lru_cache
def get_auth_settings() -> AuthSettings:
    return AuthSettings()