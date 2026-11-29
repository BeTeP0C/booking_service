from litestar import Controller, get, post
from litestar.exceptions import NotFoundException

from booking_service import storage
from booking_service.schemas.viewing import CreateViewingRequest, ViewingResponse


class ViewingController(Controller):
    path = "/viewings"
    tags = ["viewings"]

    @get()
    async def list_viewings(self) -> list[ViewingResponse]:
        return list(storage.viewings.values())

    @post()
    async def create_viewing(self, data: CreateViewingRequest) -> ViewingResponse:
        if data.property_id not in storage.properties:
            raise NotFoundException(detail="Объект не найден")
        viewing = ViewingResponse(id=storage.next_viewing_id(), **data.model_dump())
        storage.viewings[viewing.id] = viewing
        return viewing
