"""DTO для игры."""

from datetime import datetime
from typing import Optional
from .board_dto import BoardDTO


class GameDTO:

    def __init__(
        self,
        uuid: str,
        board: BoardDTO,
        game_over: bool = False,
        winner: Optional[str] = None,
        state: Optional[str] = None,
        player_x_uuid: Optional[str] = None,
        player_o_uuid: Optional[str] = None,
        current_turn_uuid: Optional[str] = None,
        is_vs_computer: Optional[bool] = None,
        created_at: Optional[datetime] = None,
    ):
        self.uuid = uuid
        self.board = board
        self.game_over = game_over
        self.winner = winner
        self.state = state
        self.player_x_uuid = player_x_uuid
        self.player_o_uuid = player_o_uuid
        self.current_turn_uuid = current_turn_uuid
        self.is_vs_computer = is_vs_computer
        self.created_at = created_at

    def to_dict(self) -> dict:
        result = {
            'uuid': self.uuid,
            'board': self.board.cells,
            'game_over': self.game_over,
            'winner': self.winner
        }

        if self.state is not None:
            result['state'] = self.state
        if self.player_x_uuid is not None:
            result['player_x_uuid'] = self.player_x_uuid
        if self.player_o_uuid is not None:
            result['player_o_uuid'] = self.player_o_uuid
        if self.current_turn_uuid is not None:
            result['current_turn_uuid'] = self.current_turn_uuid
        if self.is_vs_computer is not None:
            result['is_vs_computer'] = self.is_vs_computer
        if self.created_at is not None:
            result['created_at'] = self.created_at.isoformat() if hasattr(self.created_at, 'isoformat') else str(self.created_at)

        return result
