"""Модель сущности игрового поля для хранения."""

from typing import List


class BoardEntity:

    def __init__(self, cells: List[List[int]] = None):
        if cells is None:
            self.cells = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        else:
            self.cells = [row[:] for row in cells]
    
    def copy(self) -> 'BoardEntity':
        return BoardEntity(self.cells)
    
    def __repr__(self) -> str:
        return f"BoardEntity({self.cells})"
