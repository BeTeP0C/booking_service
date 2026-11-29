import builtins
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from booking_service.db.models import Property
from booking_service.exceptions import ConflictError, NotFoundError
from booking_service.repositories.errors import ErrorFactory, to_domain_error
from booking_service.schemas.property import (
    CreatePropertyRequest,
    PropertyResponse,
    UpdatePropertyRequest,
)

_DELETE_ERRORS: dict[str, ErrorFactory] = {
    "fk_viewings_property_id_properties": lambda: ConflictError(
        "Нельзя удалить объект: на него есть брони"
    ),
}


def _to_response(item: Property) -> PropertyResponse:
    return PropertyResponse(
        id=item.id,
        title=item.title,
        city=item.city,
        price=float(item.price),
        rooms=item.rooms,
        owner_id=item.owner_id,
        owner_name=item.owner.name,
    )


class PropertyRepository:

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list(self) -> builtins.list[PropertyResponse]:
        query = select(Property).options(selectinload(Property.owner)).order_by(Property.id)
        items = await self._session.scalars(query)
        return [_to_response(item) for item in items]

    async def get(self, property_id: int) -> PropertyResponse | None:
        item = await self._load(property_id)
        return _to_response(item) if item else None

    async def create(self, data: CreatePropertyRequest) -> PropertyResponse:
        item = Property(**data.model_dump(exclude={"price"}), price=Decimal(str(data.price)))
        self._session.add(item)
        await self._commit()
        return await self._get_existing(item.id)

    async def update(self, property_id: int, data: UpdatePropertyRequest) -> PropertyResponse:
        item = await self._session.get(Property, property_id)
        if item is None:
            raise NotFoundError("Объект не найден")
        for field, value in data.model_dump(exclude_unset=True).items():
            if value is None:
                continue
            setattr(item, field, Decimal(str(value)) if field == "price" else value)
        await self._commit()
        return await self._get_existing(property_id)

    async def delete(self, property_id: int) -> None:
        item = await self._session.get(Property, property_id)
        if item is None:
            raise NotFoundError("Объект не найден")
        await self._session.delete(item)
        await self._commit(_DELETE_ERRORS)

    async def _load(self, property_id: int) -> Property | None:
        return await self._session.get(
            Property, property_id, options=[joinedload(Property.owner)], populate_existing=True
        )

    async def _get_existing(self, property_id: int) -> PropertyResponse:
        item = await self._load(property_id)
        assert item is not None
        return _to_response(item)

    async def _commit(self, overrides: dict[str, ErrorFactory] | None = None) -> None:
        try:
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            raise to_domain_error(error, overrides) from error
