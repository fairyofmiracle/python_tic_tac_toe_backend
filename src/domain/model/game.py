"""Модель текущей игры с UUID и игровым полем."""

import enum
from datetime import datetime
from typing import Optional
from .board import Board


class GameState(str, enum.Enum):
    WAITING = "waiting"
    TURN = "turn"
    DRAW = "draw"
    WIN = "win"


class Game:
    """
    Текущая игра в крестики-нолики.
    
    Attributes:
        uuid: Уникальный идентификатор игры
        board: Игровое поле
        state: Состояние игры
        player_x_uuid: UUID игрока X
        player_o_uuid: UUID игрока O
        current_turn_uuid: UUID игрока, чей сейчас ход
        winner_uuid: UUID победителя
        is_vs_computer: Игра с компьютером
        created_at: Дата и время создания игры
    """

    def __init__(
        self,
        uuid: str,
        board: Board = None,
        state: GameState = GameState.TURN,
        player_x_uuid: Optional[str] = None,
        player_o_uuid: Optional[str] = None,
        current_turn_uuid: Optional[str] = None,
        winner_uuid: Optional[str] = None,
        is_vs_computer: bool = True,
        created_at: Optional[datetime] = None,
    ):
        self.uuid = uuid
        self.board = board if board is not None else Board()
        self.state = state
        self.player_x_uuid = player_x_uuid
        self.player_o_uuid = player_o_uuid
        self.current_turn_uuid = current_turn_uuid
        self.winner_uuid = winner_uuid
        self.is_vs_computer = is_vs_computer
        self.created_at = created_at

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Game):
            return False
        return self.uuid == other.uuid and self.board == other.board
    
    def __repr__(self) -> str:
        return f"Game(uuid='{self.uuid}', state='{self.state}', board={self.board})"
