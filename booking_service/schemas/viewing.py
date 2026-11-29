from datetime import datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field

ViewingStatus = Literal["created", "confirmed", "cancelled", "completed"]


class CreateViewingRequest(BaseModel):
    property_id: int = Field(ge=1, description="ID объекта недвижимости")
    client_id: int | None = Field(
        default=None,
        ge=1,
        description="ID клиента. Клиенту не нужен (бронирует на себя), admin обязан указать",
    )
    slot: AwareDatetime = Field(description="Дата и время просмотра с часовым поясом")


class UpdateViewingRequest(BaseModel):
    slot: AwareDatetime | None = None
    status: ViewingStatus | None = None


class ViewingResponse(BaseModel):
    id: int
    property_id: int
    client_id: int
    client_name: str
    slot: datetime
    status: ViewingStatus
