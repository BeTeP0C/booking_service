from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, delete, get, patch, post
from litestar.exceptions import (
    NotAuthorizedException,
    NotFoundException,
    PermissionDeniedException,
    ValidationException,
)

from booking_service.auth.current_user import CurrentUser
from booking_service.auth.guards import require_auth, require_roles
from booking_service.auth.permissions import ensure_can_access_viewing
from booking_service.exceptions import (
    ConflictException,
    DomainError,
    ForbiddenError,
    NotFoundError,
)
from booking_service.repositories.viewing import ViewingRepository
from booking_service.schemas.viewing import (
    CreateViewingRequest,
    UpdateViewingRequest,
    ViewingResponse,
)

_AUTH_ERRORS = [NotAuthorizedException, PermissionDeniedException, NotFoundException]


class ViewingController(Controller):
    path = "/viewings"
    tags = ["viewings"]
    guards = [require_auth]
    security = [{"BearerToken": []}]

    @get(
        summary="Список броней: client — свои, broker — по своим объектам, admin — все",
        raises=[NotAuthorizedException],
    )
    @inject
    async def list_viewings(
        self, user: FromDishka[CurrentUser], repository: FromDishka[ViewingRepository]
    ) -> list[ViewingResponse]:
        if user.role == "client":
            return await repository.list(client_id=user.id)
        if user.role == "broker":
            return await repository.list(property_owner_id=user.id)
        return await repository.list()

    @post(
        summary="Записаться на просмотр (client — на себя, admin — за любого клиента)",
        guards=[require_roles("client", "admin")],
        raises=[*_AUTH_ERRORS, ConflictException, ValidationException],
    )
    @inject
    async def create_viewing(
        self,
        data: CreateViewingRequest,
        user: FromDishka[CurrentUser],
        repository: FromDishka[ViewingRepository],
    ) -> ViewingResponse:
        if user.is_admin:
            if data.client_id is None:
                raise DomainError("Укажите client_id: за кого создаётся бронь")
            client_id = data.client_id
        elif data.client_id not in (None, user.id):
            raise ForbiddenError("Клиент может бронировать только на себя")
        else:
            client_id = user.id
        return await repository.create(data.model_copy(update={"client_id": client_id}))

    @get("/{viewing_id:int}", summary="Получить бронь по id", raises=_AUTH_ERRORS)
    @inject
    async def get_viewing(
        self,
        viewing_id: int,
        user: FromDishka[CurrentUser],
        repository: FromDishka[ViewingRepository],
    ) -> ViewingResponse:
        await self._ensure_access(viewing_id, user, repository)
        found = await repository.get(viewing_id)
        if found is None:
            raise NotFoundException(detail="Бронь не найдена")
        return found

    @patch(
        "/{viewing_id:int}",
        summary="Перенести бронь или сменить статус (участник брони или admin)",
        raises=[*_AUTH_ERRORS, ConflictException],
    )
    @inject
    async def update_viewing(
        self,
        viewing_id: int,
        data: UpdateViewingRequest,
        user: FromDishka[CurrentUser],
        repository: FromDishka[ViewingRepository],
    ) -> ViewingResponse:
        await self._ensure_access(viewing_id, user, repository)
        return await repository.update(viewing_id, data)

    @delete(
        "/{viewing_id:int}",
        summary="Удалить бронь (участник брони или admin)",
        raises=_AUTH_ERRORS,
    )
    @inject
    async def delete_viewing(
        self,
        viewing_id: int,
        user: FromDishka[CurrentUser],
        repository: FromDishka[ViewingRepository],
    ) -> None:
        await self._ensure_access(viewing_id, user, repository)
        await repository.delete(viewing_id)

    @staticmethod
    async def _ensure_access(
        viewing_id: int, user: CurrentUser, repository: ViewingRepository
    ) -> None:
        info = await repository.access_info(viewing_id)
        if info is None:
            raise NotFoundError("Бронь не найдена")
        client_id, property_owner_id = info
        ensure_can_access_viewing(user, client_id, property_owner_id)
