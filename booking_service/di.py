from typing import Any

from dishka import AsyncContainer, Provider, Scope, alias, make_async_container, provide
from dishka.integrations.litestar import LitestarProvider
from litestar import Request

from booking_service.auth.current_user import CurrentUser, load_current_user
from booking_service.auth.passwords import PasswordHasher
from booking_service.auth.tokens import TokenService
from booking_service.db.provider import DatabaseProvider
from booking_service.repositories.property import PropertyRepository
from booking_service.repositories.user import UserRepository
from booking_service.repositories.viewing import ViewingRepository
from booking_service.services.auth import AuthService


class RepositoryProvider(Provider):
    scope = Scope.REQUEST

    property_repository = provide(PropertyRepository)
    viewing_repository = provide(ViewingRepository)
    user_repository = provide(UserRepository)


class AuthProvider(Provider):
    password_hasher = provide(PasswordHasher, scope=Scope.APP)
    token_service = provide(TokenService, scope=Scope.APP)
    auth_service = provide(AuthService, scope=Scope.REQUEST)
    typed_request = alias(source=Request, provides=Request[Any, Any, Any])

    @provide(scope=Scope.REQUEST)
    async def current_user(
        self, request: Request[Any, Any, Any], tokens: TokenService, users: UserRepository
    ) -> CurrentUser:
        return await load_current_user(request, tokens, users)


def create_container() -> AsyncContainer:
    return make_async_container(
        DatabaseProvider(), RepositoryProvider(), AuthProvider(), LitestarProvider()
    )
