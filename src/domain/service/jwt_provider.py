"""
Провайдер JWT: генерация access/refresh токенов, валидация и извлечение UUID.
Использует тот же формат payload (claim "sub"), что и flask_jwt_extended.
"""

import time
from typing import Optional

import jwt
from domain.model.user import User


# Имена claim'ов, совместимые с flask_jwt_extended
CLAIM_SUB = "sub"
CLAIM_EXP = "exp"
CLAIM_IAT = "iat"
CLAIM_TYPE = "type"
TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"
ALGORITHM = "HS256"


class JwtProvider:
    """
    Генерация и валидация JWT.
    В токен сохраняется UUID пользователя (claim "sub").
    """

    def __init__(
        self,
        secret_key: str,
        access_expires_seconds: int,
        refresh_expires_seconds: int,
    ):
        self.secret_key = secret_key
        self.access_expires_seconds = access_expires_seconds
        self.refresh_expires_seconds = refresh_expires_seconds

    def create_access_token(self, user: User) -> str:
        """Генерация access-токена по пользователю. В токен записывается UUID (sub)."""
        now = int(time.time())
        payload = {
            CLAIM_SUB: str(user.uuid),
            CLAIM_IAT: now,
            CLAIM_EXP: now + self.access_expires_seconds,
            CLAIM_TYPE: TOKEN_TYPE_ACCESS,
        }
        return jwt.encode(payload, self.secret_key, algorithm=ALGORITHM)

    def create_refresh_token(self, user: User) -> str:
        """Генерация refresh-токена по пользователю. В токен записывается UUID (sub)."""
        now = int(time.time())
        payload = {
            CLAIM_SUB: str(user.uuid),
            CLAIM_IAT: now,
            CLAIM_EXP: now + self.refresh_expires_seconds,
            CLAIM_TYPE: TOKEN_TYPE_REFRESH,
        }
        return jwt.encode(payload, self.secret_key, algorithm=ALGORITHM)

    def validate_access_token(self, token: str) -> bool:
        """Проверка access-токена: подпись и срок действия."""
        try:
            payload = jwt.decode(
                token, self.secret_key, algorithms=[ALGORITHM]
            )
            return payload.get(CLAIM_TYPE) == TOKEN_TYPE_ACCESS
        except (jwt.InvalidTokenError, jwt.ExpiredSignatureError, KeyError):
            return False

    def validate_refresh_token(self, token: str) -> bool:
        """Проверка refresh-токена: подпись, срок действия и тип."""
        try:
            payload = jwt.decode(
                token, self.secret_key, algorithms=[ALGORITHM]
            )
            return payload.get(CLAIM_TYPE) == TOKEN_TYPE_REFRESH
        except (jwt.InvalidTokenError, jwt.ExpiredSignatureError, KeyError):
            return False

    def get_uuid_from_token(self, token: str) -> Optional[str]:
        """Извлечение UUID пользователя из токена (claim "sub"). При ошибке — None."""
        try:
            payload = jwt.decode(
                token, self.secret_key, algorithms=[ALGORITHM]
            )
            return payload.get(CLAIM_SUB)
        except (jwt.InvalidTokenError, jwt.ExpiredSignatureError, KeyError):
            return None
