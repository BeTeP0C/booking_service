from dishka import AsyncContainer, Provider, Scope, make_async_container, provide
from dishka.integrations.litestar import LitestarProvider

from booking_service.db.provider import DatabaseProvider
from booking_service.repositories.property import PropertyRepository
from booking_service.repositories.viewing import ViewingRepository


class RepositoryProvider(Provider):
    scope = Scope.REQUEST

    property_repository = provide(PropertyRepository)
    viewing_repository = provide(ViewingRepository)


def create_container() -> AsyncContainer:
    return make_async_container(DatabaseProvider(), RepositoryProvider(), LitestarProvider())
