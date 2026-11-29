from collections.abc import Callable

from sqlalchemy.exc import IntegrityError

from booking_service.exceptions import ConflictError, DomainError, NotFoundError

ErrorFactory = Callable[[], DomainError]

DEFAULT_CONSTRAINT_ERRORS: dict[str, ErrorFactory] = {
    "uq_viewings_property_id_slot": lambda: ConflictError("Этот слот у объекта уже занят"),
    "fk_viewings_property_id_properties": lambda: NotFoundError("Объект не найден"),
    "fk_viewings_client_id_users": lambda: NotFoundError("Клиент не найден"),
    "fk_properties_owner_id_users": lambda: NotFoundError("Владелец не найден"),
    "ix_users_email": lambda: ConflictError("Пользователь с таким email уже существует"),
}


def constraint_name(error: IntegrityError) -> str | None:
    original = getattr(error.orig, "__cause__", None)
    name = getattr(original, "constraint_name", None)
    return name if isinstance(name, str) else None


def to_domain_error(
    error: IntegrityError, overrides: dict[str, ErrorFactory] | None = None
) -> DomainError:
    mapping = {**DEFAULT_CONSTRAINT_ERRORS, **(overrides or {})}
    factory = mapping.get(constraint_name(error) or "")
    if factory is None:
        return ConflictError("Операция нарушает ограничения базы данных")
    return factory()
