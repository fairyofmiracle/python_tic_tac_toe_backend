"""DTO для игрового поля."""

from typing import List


class BoardDTO:
    
    def __init__(self, cells: List[List[int]] = None):
        self.cells = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        if cells:
            self.cells = [row[:] for row in cells]
    
    def to_dict(self) -> dict:
        return {'cells': self.cells}
    
    @classmethod
    def from_dict(cls, data: dict) -> 'BoardDTO':
        cells = data.get('cells', data.get('board')) # Handle both 'board' and 'cells' keys just in case
        return cls(cells=cells)
