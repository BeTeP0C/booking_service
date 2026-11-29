from dataclasses import dataclass
from typing import Any, Literal, cast

import jwt
from litestar import Request

from booking_service.auth.tokens import TokenService
from booking_service.exceptions import UnauthorizedError
from booking_service.repositories.user import UserRepository

Role = Literal["client", "broker", "admin"]


@dataclass(frozen=True, slots=True)
class CurrentUser:
    id: int
    name: str
    role: Role

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


def _bearer_token(request: Request[Any, Any, Any]) -> str:
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise UnauthorizedError("Требуется заголовок Authorization: Bearer <token>")
    return token.strip()


async def load_current_user(
    request: Request[Any, Any, Any], tokens: TokenService, users: UserRepository
) -> CurrentUser:
    try:
        payload = tokens.decode(_bearer_token(request))
        user_id = int(str(payload["sub"]))
    except jwt.ExpiredSignatureError as error:
        raise UnauthorizedError("Срок действия токена истёк") from error
    except (jwt.InvalidTokenError, ValueError) as error:
        raise UnauthorizedError("Невалидный токен") from error

    user = await users.get(user_id)
    if user is None:
        raise UnauthorizedError("Пользователь из токена не найден")
    return CurrentUser(id=user.id, name=user.name, role=cast(Role, user.role.name))
