from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from booking_service.auth.passwords import BCRYPT_MAX_PASSWORD_BYTES

PublicRole = Literal["client", "broker"]


class RegisterRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr
    password: str = Field(min_length=8, description="Пароль, от 8 символов")
    name: str = Field(min_length=1, max_length=100)
    role: PublicRole = Field(default="client", description="client или broker")

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > BCRYPT_MAX_PASSWORD_BYTES:
            raise ValueError(f"Пароль длиннее {BCRYPT_MAX_PASSWORD_BYTES} байт")
        return value


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Время жизни токена в секундах")
