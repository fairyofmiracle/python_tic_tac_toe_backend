"""Модель ответа с токенами после авторизации или обновления."""

from dataclasses import dataclass


@dataclass
class JwtResponse:
    """Ответ с типом авторизации и парой токенов (access + refresh)."""
    type: str       # например "Bearer"
    access_token: str
    refresh_token: str

    def to_dict(self):
        """Для сериализации в JSON (в API возвращаем camelCase: accessToken, refreshToken)."""
        return {
            "type": self.type,
            "accessToken": self.access_token,
            "refreshToken": self.refresh_token,
        }
