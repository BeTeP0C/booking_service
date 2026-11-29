import uvicorn
from litestar import Litestar, get

from booking_service.controllers.property import PropertyController
from booking_service.controllers.viewing import ViewingController


@get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


app = Litestar(route_handlers=[health, PropertyController, ViewingController])


def main() -> None:
    print("Booking service запущен")
    uvicorn.run("booking_service.main:app", host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
