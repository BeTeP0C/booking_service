from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, get, post
from litestar.exceptions import NotFoundException

from booking_service.repositories.property import PropertyRepository
from booking_service.schemas.property import CreatePropertyRequest, PropertyResponse


class PropertyController(Controller):
    path = "/properties"
    tags = ["properties"]

    @get(summary="Список объектов недвижимости")
    @inject
    async def list_properties(
        self, repository: FromDishka[PropertyRepository]
    ) -> list[PropertyResponse]:
        return await repository.list_all()

    @post(summary="Создать объект недвижимости")
    @inject
    async def create_property(
        self, data: CreatePropertyRequest, repository: FromDishka[PropertyRepository]
    ) -> PropertyResponse:
        return await repository.add(data)

    @get("/{property_id:int}", summary="Получить объект по id", raises=[NotFoundException])
    @inject
    async def get_property(
        self, property_id: int, repository: FromDishka[PropertyRepository]
    ) -> PropertyResponse:
        found = await repository.get(property_id)
        if found is None:
            raise NotFoundException(detail="Объект не найден")
        return found
