"""Модель запроса для обновления токенов (передаётся только refreshToken)."""

from dataclasses import dataclass


@dataclass
class RefreshJwtRequest:
    """Тело запроса на обновление access или refresh токена."""
    refresh_token: str
