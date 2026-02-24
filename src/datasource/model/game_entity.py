"""Модель сущности игры для хранения."""

from .board_entity import BoardEntity


class GameEntity:

    def __init__(self, uuid: str, board: BoardEntity = None):
        self.uuid = uuid
        self.board = board if board is not None else BoardEntity()
    
    def __repr__(self) -> str:
        return f"GameEntity(uuid='{self.uuid}', board={self.board})"
