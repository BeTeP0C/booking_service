from litestar import Controller, get, post
from litestar.exceptions import NotFoundException

from booking_service import storage
from booking_service.schemas.property import CreatePropertyRequest, PropertyResponse


class PropertyController(Controller):
    path = "/properties"
    tags = ["properties"]

    @get()
    async def list_properties(self) -> list[PropertyResponse]:
        return list(storage.properties.values())

    @post()
    async def create_property(self, data: CreatePropertyRequest) -> PropertyResponse:
        new_property = PropertyResponse(id=storage.next_property_id(), **data.model_dump())
        storage.properties[new_property.id] = new_property
        return new_property

    @get("/{property_id:int}")
    async def get_property(self, property_id: int) -> PropertyResponse:
        found = storage.properties.get(property_id)
        if found is None:
            raise NotFoundException(detail="Объект не найден")
        return found
