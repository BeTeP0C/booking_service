from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, delete, get, patch, post
from litestar.exceptions import NotFoundException

from booking_service.exceptions import ConflictException
from booking_service.repositories.property import PropertyRepository
from booking_service.schemas.property import (
    CreatePropertyRequest,
    PropertyResponse,
    UpdatePropertyRequest,
)


class PropertyController(Controller):
    path = "/properties"
    tags = ["properties"]

    @get(summary="Список объектов недвижимости")
    @inject
    async def list_properties(
        self, repository: FromDishka[PropertyRepository]
    ) -> list[PropertyResponse]:
        return await repository.list()

    @post(summary="Создать объект недвижимости", raises=[NotFoundException])
    @inject
    async def create_property(
        self, data: CreatePropertyRequest, repository: FromDishka[PropertyRepository]
    ) -> PropertyResponse:
        return await repository.create(data)

    @get("/{property_id:int}", summary="Получить объект по id", raises=[NotFoundException])
    @inject
    async def get_property(
        self, property_id: int, repository: FromDishka[PropertyRepository]
    ) -> PropertyResponse:
        found = await repository.get(property_id)
        if found is None:
            raise NotFoundException(detail="Объект не найден")
        return found

    @patch("/{property_id:int}", summary="Изменить объект", raises=[NotFoundException])
    @inject
    async def update_property(
        self,
        property_id: int,
        data: UpdatePropertyRequest,
        repository: FromDishka[PropertyRepository],
    ) -> PropertyResponse:
        return await repository.update(property_id, data)

    @delete(
        "/{property_id:int}",
        summary="Удалить объект",
        raises=[NotFoundException, ConflictException],
    )
    @inject
    async def delete_property(
        self, property_id: int, repository: FromDishka[PropertyRepository]
    ) -> None:
        await repository.delete(property_id)
