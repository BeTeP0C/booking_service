from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from booking_service.db.models import Role, User
from booking_service.repositories.errors import to_domain_error


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> User | None:
        query = select(User).options(joinedload(User.role)).where(User.email == email)
        result: User | None = await self._session.scalar(query)
        return result

    async def get(self, user_id: int) -> User | None:
        return await self._session.get(User, user_id, options=[joinedload(User.role)])

    async def create(self, *, name: str, email: str, password_hash: str, role_name: str) -> User:
        role_id = await self._session.scalar(select(Role.id).where(Role.name == role_name))
        if role_id is None:
            raise RuntimeError(f"Роль {role_name!r} не найдена — примените миграции")
        user = User(name=name, email=email, password_hash=password_hash, role_id=role_id)
        self._session.add(user)
        try:
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            raise to_domain_error(error) from error
        created = await self._session.get(
            User, user.id, options=[joinedload(User.role)], populate_existing=True
        )
        assert created is not None
        return created
