from typing import Any

from litestar import Request, Response
from litestar.exceptions import HTTPException
from litestar.status_codes import (
    HTTP_401_UNAUTHORIZED,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
)


class DomainError(Exception):
    """Ошибка бизнес-логики, которую репозиторий отдаёт наверх вместо ошибки БД."""

    status_code: int = 400

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NotFoundError(DomainError):
    status_code = HTTP_404_NOT_FOUND


class ConflictError(DomainError):
    status_code = HTTP_409_CONFLICT


class UnauthorizedError(DomainError):
    status_code = HTTP_401_UNAUTHORIZED


def domain_error_handler(_: Request[Any, Any, Any], exc: DomainError) -> Response[Any]:
    return Response(
        content={"status_code": exc.status_code, "detail": exc.detail},
        status_code=exc.status_code,
    )


class ConflictException(HTTPException):
    """Нужен только для документации 409 в OpenAPI (raises=[...] у обработчиков)."""

    status_code = HTTP_409_CONFLICT
