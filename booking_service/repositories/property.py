from itertools import count

from booking_service.schemas.property import CreatePropertyRequest, PropertyResponse


class PropertyRepository:
    """Хранилище объектов недвижимости. Пока в памяти, позже — Postgres."""

    def __init__(self) -> None:
        self._items: dict[int, PropertyResponse] = {}
        self._ids = count(1)

    async def list_all(self) -> list[PropertyResponse]:
        return list(self._items.values())

    async def get(self, property_id: int) -> PropertyResponse | None:
        return self._items.get(property_id)

    async def add(self, data: CreatePropertyRequest) -> PropertyResponse:
        item = PropertyResponse(id=next(self._ids), **data.model_dump())
        self._items[item.id] = item
        return item
