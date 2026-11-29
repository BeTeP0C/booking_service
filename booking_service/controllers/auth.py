from dishka.integrations.litestar import FromDishka, inject
from litestar import Controller, post
from litestar.exceptions import NotAuthorizedException
from litestar.status_codes import HTTP_200_OK

from booking_service.exceptions import ConflictException
from booking_service.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from booking_service.services.auth import AuthService


class AuthController(Controller):
    path = "/auth"
    tags = ["auth"]

    @post("/register", summary="Регистрация (client или broker)", raises=[ConflictException])
    @inject
    async def register(
        self, data: RegisterRequest, service: FromDishka[AuthService]
    ) -> UserResponse:
        return await service.register(data)

    @post(
        "/login",
        summary="Вход: выдаёт JWT access-токен",
        status_code=HTTP_200_OK,
        raises=[NotAuthorizedException],
    )
    @inject
    async def login(self, data: LoginRequest, service: FromDishka[AuthService]) -> TokenResponse:
        return await service.login(data)
