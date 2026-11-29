from datetime import UTC, datetime, timedelta

import jwt

from booking_service.config import Settings


class TokenService:
    def __init__(self, settings: Settings) -> None:
        self._secret = settings.jwt_secret_key
        self._algorithm = settings.jwt_algorithm
        self.access_ttl = timedelta(minutes=settings.jwt_access_token_ttl_minutes)

    def create_access_token(self, user_id: int, role: str) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": str(user_id),
            "role": role,
            "iat": now,
            "exp": now + self.access_ttl,
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def decode(self, token: str) -> dict[str, object]:
        payload: dict[str, object] = jwt.decode(
            token, self._secret, algorithms=[self._algorithm], options={"require": ["exp", "sub"]}
        )
        return payload
