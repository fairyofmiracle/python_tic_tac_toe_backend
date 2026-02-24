"""Модель запроса для авторизации по логину и паролю (получение JWT)."""

from dataclasses import dataclass


@dataclass
class JwtRequest:
    """Тело запроса на логин: логин и пароль пользователя."""
    login: str
    password: str
