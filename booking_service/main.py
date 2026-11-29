import uvicorn
from dishka.integrations.litestar import setup_dishka
from litestar import Litestar, get
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import SwaggerRenderPlugin
from litestar.openapi.spec import Components, SecurityScheme

from booking_service.controllers.auth import AuthController
from booking_service.controllers.property import PropertyController
from booking_service.controllers.viewing import ViewingController
from booking_service.di import create_container
from booking_service.exceptions import DomainError, domain_error_handler


@get("/health", summary="Проверка работоспособности", tags=["service"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


def create_app() -> Litestar:
    container = create_container()
    app = Litestar(
        route_handlers=[health, AuthController, PropertyController, ViewingController],
        openapi_config=OpenAPIConfig(
            title="Booking Service API",
            version="0.1.0",
            description="API сервиса бронирования просмотров объектов недвижимости.",
            path="/schema",
            render_plugins=[SwaggerRenderPlugin()],
            components=Components(
                security_schemes={
                    "BearerToken": SecurityScheme(
                        type="http",
                        scheme="bearer",
                        bearer_format="JWT",
                        description="access_token из POST /auth/login",
                    )
                }
            ),
        ),
        exception_handlers={DomainError: domain_error_handler},
        on_shutdown=[container.close],
    )
    setup_dishka(container=container, app=app)
    return app


app = create_app()


def main() -> None:
    print("Booking service запущен")
    uvicorn.run("booking_service.main:app", host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
