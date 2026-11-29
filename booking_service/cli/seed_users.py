"""Создаёт роли и демо-пользователей, чтобы было на кого ссылаться owner_id/client_id.

Пока нет эндпоинтов для пользователей (появятся вместе с авторизацией),
это единственный способ завести их без ручного SQL.
"""

import argparse
import asyncio

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import create_async_engine

from booking_service.config import get_settings
from booking_service.db.models import Role, User

ROLES = ("broker", "client")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Создаёт роли и демо-пользователей в БД.")
    parser.add_argument(
        "--count",
        type=int,
        default=3,
        help="сколько пользователей каждой роли создать (по умолчанию: 3)",
    )
    return parser.parse_args(argv)


async def seed_users(count: int) -> None:
    engine = create_async_engine(get_settings().database_url)
    async with engine.begin() as conn:
        await conn.execute(
            insert(Role).values([{"name": name} for name in ROLES]).on_conflict_do_nothing()
        )
        roles = await conn.execute(select(Role.name, Role.id))
        role_by_name: dict[str, int] = {name: role_id for name, role_id in roles}
        users = [
            {
                "name": f"{role.capitalize()} {i}",
                "email": f"{role}{i}@example.com",
                "password_hash": "not-a-real-hash",
                "role_id": role_by_name[role],
            }
            for role in ROLES
            for i in range(1, count + 1)
        ]
        await conn.execute(insert(User).values(users).on_conflict_do_nothing())
        rows = await conn.execute(User.__table__.select().order_by(User.id))
        for row in rows:
            print(f"Пользователь id={row.id}: {row.name} <{row.email}>")
    await engine.dispose()


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    asyncio.run(seed_users(args.count))


if __name__ == "__main__":
    main()
