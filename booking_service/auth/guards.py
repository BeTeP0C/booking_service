from typing import Any

from dishka import AsyncContainer
from litestar.connection import ASGIConnection
from litestar.handlers.base import BaseRouteHandler
from litestar.types import Guard

from booking_service.auth.current_user import CurrentUser, Role
from booking_service.exceptions import ForbiddenError


async def _current_user(connection: ASGIConnection[Any, Any, Any, Any]) -> CurrentUser:
    container: AsyncContainer = connection.state.dishka_container
    return await container.get(CurrentUser)


async def require_auth(connection: ASGIConnection[Any, Any, Any, Any], _: BaseRouteHandler) -> None:
    await _current_user(connection)


def require_roles(*roles: Role) -> Guard:
    async def guard(connection: ASGIConnection[Any, Any, Any, Any], _: BaseRouteHandler) -> None:
        user = await _current_user(connection)
        if user.role not in roles:
            raise ForbiddenError("Недостаточно прав для этого действия")

    return guard
