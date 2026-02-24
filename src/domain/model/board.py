"""Модель игрового поля в виде целочисленной матрицы."""

from typing import List


class Board:
    """
    Игровое поле 3x3 для крестиков-ноликов.
    
    Значения ячеек:
        0 - пустая клетка
        1 - X (игрок)
        2 - O (компьютер)
    """
    
    EMPTY = 0
    PLAYER_X = 1 
    PLAYER_O = 2  
    
    def __init__(self, cells: List[List[int]] = None):

        if cells is None:
            self.cells = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        else:
            self.cells = [row[:] for row in cells]
    
    def get_cell(self, row: int, col: int) -> int:
        return self.cells[row][col]
    
    def set_cell(self, row: int, col: int, value: int) -> None:
        self.cells[row][col] = value
    
    def get_empty_cells(self) -> List[tuple]:
        empty = []
        for i in range(3):
            for j in range(3):
                if self.cells[i][j] == self.EMPTY:
                    empty.append((i, j))
        return empty
    
    def is_full(self) -> bool:
        return len(self.get_empty_cells()) == 0
    
    def copy(self) -> 'Board':
        return Board(self.cells)
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Board):
            return False
        return self.cells == other.cells
    
    def __repr__(self) -> str:
        return f"Board({self.cells})"
