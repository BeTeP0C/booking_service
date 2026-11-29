from booking_service.auth.current_user import CurrentUser
from booking_service.exceptions import ForbiddenError


def ensure_can_manage_property(user: CurrentUser, owner_id: int) -> None:
    if user.is_admin or (user.role == "broker" and owner_id == user.id):
        return
    raise ForbiddenError("Можно изменять только свои объекты")


def ensure_can_access_viewing(user: CurrentUser, client_id: int, property_owner_id: int) -> None:
    if user.is_admin:
        return
    if user.role == "client" and client_id == user.id:
        return
    if user.role == "broker" and property_owner_id == user.id:
        return
    raise ForbiddenError("Нет доступа к этой брони")
