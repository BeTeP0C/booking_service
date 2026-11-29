from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, delete, get, patch, post
from litestar.exceptions import NotFoundException

from booking_service.exceptions import ConflictException
from booking_service.repositories.viewing import ViewingRepository
from booking_service.schemas.viewing import (
    CreateViewingRequest,
    UpdateViewingRequest,
    ViewingResponse,
)


class ViewingController(Controller):
    path = "/viewings"
    tags = ["viewings"]

    @get(summary="Список записей на просмотр")
    @inject
    async def list_viewings(
        self, repository: FromDishka[ViewingRepository]
    ) -> list[ViewingResponse]:
        return await repository.list()

    @post(summary="Записаться на просмотр", raises=[NotFoundException, ConflictException])
    @inject
    async def create_viewing(
        self, data: CreateViewingRequest, repository: FromDishka[ViewingRepository]
    ) -> ViewingResponse:
        return await repository.create(data)

    @get("/{viewing_id:int}", summary="Получить бронь по id", raises=[NotFoundException])
    @inject
    async def get_viewing(
        self, viewing_id: int, repository: FromDishka[ViewingRepository]
    ) -> ViewingResponse:
        found = await repository.get(viewing_id)
        if found is None:
            raise NotFoundException(detail="Бронь не найдена")
        return found

    @patch(
        "/{viewing_id:int}",
        summary="Перенести бронь или сменить статус",
        raises=[NotFoundException, ConflictException],
    )
    @inject
    async def update_viewing(
        self,
        viewing_id: int,
        data: UpdateViewingRequest,
        repository: FromDishka[ViewingRepository],
    ) -> ViewingResponse:
        return await repository.update(viewing_id, data)

    @delete("/{viewing_id:int}", summary="Удалить бронь", raises=[NotFoundException])
    @inject
    async def delete_viewing(
        self, viewing_id: int, repository: FromDishka[ViewingRepository]
    ) -> None:
        await repository.delete(viewing_id)
