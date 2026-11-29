from booking_service.auth.passwords import PasswordHasher
from booking_service.auth.tokens import TokenService
from booking_service.db.models import User
from booking_service.exceptions import UnauthorizedError
from booking_service.repositories.user import UserRepository
from booking_service.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

INVALID_CREDENTIALS = "Неверный email или пароль"


def _to_response(user: User) -> UserResponse:
    return UserResponse(id=user.id, email=user.email, name=user.name, role=user.role.name)


class AuthService:
    def __init__(self, users: UserRepository, hasher: PasswordHasher, tokens: TokenService) -> None:
        self._users = users
        self._hasher = hasher
        self._tokens = tokens

    async def register(self, data: RegisterRequest) -> UserResponse:
        user = await self._users.create(
            name=data.name,
            email=data.email,
            password_hash=await self._hasher.hash(data.password),
            role_name=data.role,
        )
        return _to_response(user)

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self._users.get_by_email(data.email)
        password_ok = await self._hasher.verify(data.password, user.password_hash if user else None)
        if user is None or not password_ok:
            raise UnauthorizedError(INVALID_CREDENTIALS)
        token = self._tokens.create_access_token(user.id, user.role.name)
        return TokenResponse(
            access_token=token, expires_in=int(self._tokens.access_ttl.total_seconds())
        )
