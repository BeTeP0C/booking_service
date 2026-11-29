from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CreateViewingRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    property_id: int = Field(ge=1, description="ID объекта недвижимости")
    client_name: str = Field(min_length=1, max_length=100, description="Имя клиента")
    slot: datetime = Field(description="Дата и время просмотра")


class ViewingResponse(BaseModel):
    id: int
    property_id: int
    client_name: str
    slot: datetime
