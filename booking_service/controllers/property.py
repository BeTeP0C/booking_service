from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, delete, get, patch, post
from litestar.exceptions import (
    NotAuthorizedException,
    NotFoundException,
    PermissionDeniedException,
)

from booking_service.auth.current_user import CurrentUser
from booking_service.auth.guards import require_auth, require_roles
from booking_service.auth.permissions import ensure_can_manage_property
from booking_service.exceptions import ConflictException, ForbiddenError, NotFoundError
from booking_service.repositories.property import PropertyRepository
from booking_service.schemas.property import (
    CreatePropertyRequest,
    PropertyResponse,
    UpdatePropertyRequest,
)

BROKER_OR_ADMIN = require_roles("broker", "admin")


class PropertyController(Controller):
    path = "/properties"
    tags = ["properties"]
    guards = [require_auth]
    security = [{"BearerToken": []}]

    @get(summary="Список объектов недвижимости", raises=[NotAuthorizedException])
    @inject
    async def list_properties(
        self, repository: FromDishka[PropertyRepository]
    ) -> list[PropertyResponse]:
        return await repository.list()

    @post(
        summary="Создать объект (broker — себе, admin — любому владельцу)",
        guards=[BROKER_OR_ADMIN],
        raises=[NotAuthorizedException, PermissionDeniedException, NotFoundException],
    )
    @inject
    async def create_property(
        self,
        data: CreatePropertyRequest,
        user: FromDishka[CurrentUser],
        repository: FromDishka[PropertyRepository],
    ) -> PropertyResponse:
        if user.is_admin:
            owner_id = data.owner_id or user.id
        elif data.owner_id not in (None, user.id):
            raise ForbiddenError("Брокер может создавать объекты только на себя")
        else:
            owner_id = user.id
        return await repository.create(data.model_copy(update={"owner_id": owner_id}))

    @get(
        "/{property_id:int}",
        summary="Получить объект по id",
        raises=[NotAuthorizedException, NotFoundException],
    )
    @inject
    async def get_property(
        self, property_id: int, repository: FromDishka[PropertyRepository]
    ) -> PropertyResponse:
        found = await repository.get(property_id)
        if found is None:
            raise NotFoundException(detail="Объект не найден")
        return found

    @patch(
        "/{property_id:int}",
        summary="Изменить объект (broker — свой, admin — любой)",
        guards=[BROKER_OR_ADMIN],
        raises=[NotAuthorizedException, PermissionDeniedException, NotFoundException],
    )
    @inject
    async def update_property(
        self,
        property_id: int,
        data: UpdatePropertyRequest,
        user: FromDishka[CurrentUser],
        repository: FromDishka[PropertyRepository],
    ) -> PropertyResponse:
        await self._ensure_manageable(property_id, user, repository)
        return await repository.update(property_id, data)

    @delete(
        "/{property_id:int}",
        summary="Удалить объект (broker — свой, admin — любой)",
        guards=[BROKER_OR_ADMIN],
        raises=[
            NotAuthorizedException,
            PermissionDeniedException,
            NotFoundException,
            ConflictException,
        ],
    )
    @inject
    async def delete_property(
        self,
        property_id: int,
        user: FromDishka[CurrentUser],
        repository: FromDishka[PropertyRepository],
    ) -> None:
        await self._ensure_manageable(property_id, user, repository)
        await repository.delete(property_id)

    @staticmethod
    async def _ensure_manageable(
        property_id: int, user: CurrentUser, repository: PropertyRepository
    ) -> None:
        found = await repository.get(property_id)
        if found is None:
            raise NotFoundError("Объект не найден")
        ensure_can_manage_property(user, found.owner_id)
