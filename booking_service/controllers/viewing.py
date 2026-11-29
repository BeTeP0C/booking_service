from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, get, post
from litestar.exceptions import NotFoundException

from booking_service.repositories.property import PropertyRepository
from booking_service.repositories.viewing import ViewingRepository
from booking_service.schemas.viewing import CreateViewingRequest, ViewingResponse


class ViewingController(Controller):
    path = "/viewings"
    tags = ["viewings"]

    @get(summary="Список записей на просмотр")
    @inject
    async def list_viewings(
        self, repository: FromDishka[ViewingRepository]
    ) -> list[ViewingResponse]:
        return await repository.list_all()

    @post(summary="Записаться на просмотр", raises=[NotFoundException])
    @inject
    async def create_viewing(
        self,
        data: CreateViewingRequest,
        repository: FromDishka[ViewingRepository],
        properties: FromDishka[PropertyRepository],
    ) -> ViewingResponse:
        if await properties.get(data.property_id) is None:
            raise NotFoundException(detail="Объект не найден")
        return await repository.add(data)
