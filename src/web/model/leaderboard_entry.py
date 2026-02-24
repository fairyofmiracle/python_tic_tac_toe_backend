"""
Модель одной записи в таблице лидеров для ответа API.
Не таблица в БД — DTO с данными игрока и соотношением побед.
"""

from dataclasses import dataclass
from typing import Union


@dataclass
class LeaderboardEntry:
    """
    Игрок в таблице лидеров: UUID, логин и соотношение побед.
    Соотношение = победы / (поражения + ничьи), float.
    """
    uuid: str
    login: str
    win_ratio: Union[float, str]

    def to_dict(self) -> dict:
        """Для сериализации в JSON (camelCase по желанию API)."""
        return {
            "uuid": self.uuid,
            "login": self.login,
            "win_ratio": self.win_ratio,
        }
