from pydantic import BaseModel, ConfigDict, Field


class CreatePropertyRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200, description="Название объекта")
    city: str = Field(min_length=1, max_length=100, description="Город")
    price: float = Field(gt=0, description="Цена за ночь")
    rooms: int = Field(ge=1, le=50, description="Количество комнат")
    owner_id: int | None = Field(
        default=None,
        ge=1,
        description="ID владельца. Брокеру не нужен (владелец — он сам), admin может указать",
    )


class UpdatePropertyRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=200)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, gt=0)
    rooms: int | None = Field(default=None, ge=1, le=50)


class PropertyResponse(BaseModel):
    id: int
    title: str
    city: str
    price: float
    rooms: int
    owner_id: int
    owner_name: str
