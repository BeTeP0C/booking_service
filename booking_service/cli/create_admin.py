import argparse
import asyncio
import getpass
import sys

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from booking_service.auth.passwords import BCRYPT_MAX_PASSWORD_BYTES, hash_password
from booking_service.config import get_settings
from booking_service.exceptions import DomainError
from booking_service.repositories.user import UserRepository


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Создаёт администратора booking-service.")
    parser.add_argument("--email", required=True, help="email администратора")
    parser.add_argument("--name", default="Admin", help="имя (по умолчанию: Admin)")
    return parser.parse_args(argv)


def read_password() -> str:
    if sys.stdin.isatty():
        return getpass.getpass("Пароль: ")
    return sys.stdin.readline().rstrip("\n")


async def create_admin(email: str, name: str, password: str) -> None:
    engine = create_async_engine(get_settings().database_url)
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            user = await UserRepository(session).create(
                name=name,
                email=email.strip().lower(),
                password_hash=hash_password(password),
                role_name="admin",
            )
            print(f"Создан admin id={user.id} <{user.email}>")
    finally:
        await engine.dispose()


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    password = read_password()
    if len(password) < 8 or len(password.encode()) > BCRYPT_MAX_PASSWORD_BYTES:
        sys.exit(f"Пароль должен быть от 8 символов и не длиннее {BCRYPT_MAX_PASSWORD_BYTES} байт")
    try:
        asyncio.run(create_admin(args.email, args.name, password))
    except DomainError as error:
        sys.exit(error.detail)


if __name__ == "__main__":
    main()
