import builtins
from typing import cast

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from booking_service.db.models import Property, Viewing
from booking_service.exceptions import NotFoundError
from booking_service.repositories.errors import to_domain_error
from booking_service.schemas.viewing import (
    CreateViewingRequest,
    UpdateViewingRequest,
    ViewingResponse,
    ViewingStatus,
)


def _to_response(item: Viewing) -> ViewingResponse:
    return ViewingResponse(
        id=item.id,
        property_id=item.property_id,
        client_id=item.client_id,
        client_name=item.client.name,
        slot=item.slot,
        status=cast(ViewingStatus, item.status),
    )


class ViewingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list(
        self, *, client_id: int | None = None, property_owner_id: int | None = None
    ) -> builtins.list[ViewingResponse]:
        query = select(Viewing).options(selectinload(Viewing.client)).order_by(Viewing.id)
        if client_id is not None:
            query = query.where(Viewing.client_id == client_id)
        if property_owner_id is not None:
            query = query.join(Viewing.property).where(Property.owner_id == property_owner_id)
        items = await self._session.scalars(query)
        return [_to_response(item) for item in items]

    async def access_info(self, viewing_id: int) -> tuple[int, int] | None:
        query = (
            select(Viewing.client_id, Property.owner_id)
            .join(Viewing.property)
            .where(Viewing.id == viewing_id)
        )
        row = (await self._session.execute(query)).one_or_none()
        return (row.client_id, row.owner_id) if row else None

    async def get(self, viewing_id: int) -> ViewingResponse | None:
        item = await self._load(viewing_id)
        return _to_response(item) if item else None

    async def create(self, data: CreateViewingRequest) -> ViewingResponse:
        item = Viewing(**data.model_dump())
        self._session.add(item)
        await self._commit()
        return await self._get_existing(item.id)

    async def update(self, viewing_id: int, data: UpdateViewingRequest) -> ViewingResponse:
        item = await self._session.get(Viewing, viewing_id)
        if item is None:
            raise NotFoundError("Бронь не найдена")
        for field, value in data.model_dump(exclude_unset=True).items():
            if value is not None:
                setattr(item, field, value)
        await self._commit()
        return await self._get_existing(viewing_id)

    async def delete(self, viewing_id: int) -> None:
        item = await self._session.get(Viewing, viewing_id)
        if item is None:
            raise NotFoundError("Бронь не найдена")
        await self._session.delete(item)
        await self._commit()

    async def _load(self, viewing_id: int) -> Viewing | None:
        return await self._session.get(
            Viewing, viewing_id, options=[joinedload(Viewing.client)], populate_existing=True
        )

    async def _get_existing(self, viewing_id: int) -> ViewingResponse:
        item = await self._load(viewing_id)
        assert item is not None
        return _to_response(item)

    async def _commit(self) -> None:
        try:
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            raise to_domain_error(error) from error
