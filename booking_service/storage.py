from itertools import count

from booking_service.schemas.property import PropertyResponse
from booking_service.schemas.viewing import ViewingResponse

properties: dict[int, PropertyResponse] = {}
viewings: dict[int, ViewingResponse] = {}

_property_ids = count(1)
_viewing_ids = count(1)


def next_property_id() -> int:
    return next(_property_ids)


def next_viewing_id() -> int:
    return next(_viewing_ids)
