from itertools import count

from booking_service.schemas.viewing import CreateViewingRequest, ViewingResponse


class ViewingRepository:
    """Хранилище записей на просмотр. Пока в памяти, позже — Postgres."""

    def __init__(self) -> None:
        self._items: dict[int, ViewingResponse] = {}
        self._ids = count(1)

    async def list_all(self) -> list[ViewingResponse]:
        return list(self._items.values())

    async def get(self, viewing_id: int) -> ViewingResponse | None:
        return self._items.get(viewing_id)

    async def add(self, data: CreateViewingRequest) -> ViewingResponse:
        item = ViewingResponse(id=next(self._ids), **data.model_dump())
        self._items[item.id] = item
        return item
