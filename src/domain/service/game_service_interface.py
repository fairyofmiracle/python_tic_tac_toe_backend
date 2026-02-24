"""Интерфейс сервиса игры."""

from abc import ABC, abstractmethod
from typing import Tuple, Optional

from domain.model import Game, Board


class IGameService(ABC):

    @abstractmethod
    def get_next_move(self, game: Game) -> Game:
        pass
    
    @abstractmethod
    def validate_board(self, old_board: Board, new_board: Board, player_mark: int) -> bool:
        pass
    
    @abstractmethod
    def check_game_over(self, game: Game) -> Tuple[bool, Optional[str], Optional[str]]:
        pass
