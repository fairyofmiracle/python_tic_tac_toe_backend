"""Реализация сервиса игры с алгоритмом Минимакс."""

from typing import Tuple, Optional, List

from domain.model import Game, Board
from .game_service_interface import IGameService


class GameService(IGameService):

    def __init__(self, repository=None):
        self.repository = repository

    def get_completed_games(self, user_uuid: str) -> List[Game]:
        """Все завершённые игры пользователя (победа или ничья)."""
        return self.repository.get_completed_by_user_uuid(user_uuid)

    def get_top_players(self, n: int) -> List[Tuple[str, str, float]]:
        """Первые N лучших игроков по соотношению побед. Возвращает список (uuid, login, win_ratio)."""
        return self.repository.get_top_players_by_win_ratio(n)
    
    def get_next_move(self, game: Game) -> Game:
        if not game.is_vs_computer:
            # В игре между людьми ход делается через эндпоинт по очереди,
            # и этот метод не должен вызываться для хода компьютера.
            return game

        board = game.board
        empty_cells = board.get_empty_cells()
        if not empty_cells:
            return game

        best_score = float('-inf')
        best_move = None
        
        for row, col in empty_cells:
            board.set_cell(row, col, Board.PLAYER_O)
            score = self._minimax(board, 0, False)
            board.set_cell(row, col, Board.EMPTY)

            if score > best_score:
                best_score = score
                best_move = (row, col)

        if best_move:
            board.set_cell(best_move[0], best_move[1], Board.PLAYER_O)
        
        return game
    
    def _minimax(self, board: Board, depth: int, is_maximizing: bool) -> int:
        winner = self._get_board_winner(board)
        
        if winner == Board.PLAYER_O:
            return 10 - depth
        elif winner == Board.PLAYER_X:
            return depth - 10
        elif board.is_full():
            return 0
        
        empty_cells = board.get_empty_cells()
        
        if is_maximizing:
            best_score = float('-inf')
            for row, col in empty_cells:
                board.set_cell(row, col, Board.PLAYER_O)
                score = self._minimax(board, depth + 1, False)
                board.set_cell(row, col, Board.EMPTY)
                best_score = max(best_score, score)
            return best_score
        else:
            best_score = float('inf')
            for row, col in empty_cells:
                board.set_cell(row, col, Board.PLAYER_X)
                score = self._minimax(board, depth + 1, True)
                board.set_cell(row, col, Board.EMPTY)
                best_score = min(best_score, score)
            return best_score
    
    def _get_board_winner(self, board: Board) -> Optional[int]:
        cells = board.cells
        for row in cells:
            if row[0] != Board.EMPTY and row[0] == row[1] == row[2]:
                return row[0]
        for col in range(3):
            if cells[0][col] != Board.EMPTY and cells[0][col] == cells[1][col] == cells[2][col]:
                return cells[0][col]
        if cells[0][0] != Board.EMPTY and cells[0][0] == cells[1][1] == cells[2][2]:
            return cells[0][0]
        if cells[0][2] != Board.EMPTY and cells[0][2] == cells[1][1] == cells[2][0]:
            return cells[0][2]
        return None
    
    def validate_board(self, old_board: Board, new_board: Board, player_mark: int) -> bool:
        changes_count = 0
        correct_player_added = False
        
        for i in range(3):
            for j in range(3):
                old_val = old_board.get_cell(i, j)
                new_val = new_board.get_cell(i, j)
                
                if old_val != new_val:
                    changes_count += 1
                    if old_val != Board.EMPTY:
                        return False
                    if new_val != player_mark:
                        return False
                    correct_player_added = True

        return changes_count == 1 and correct_player_added
    
    def check_game_over(self, game: Game) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Проверка завершения игры.
        Возвращает (is_over, mark, winner_uuid)
        """
        from domain.model.game import GameState
        board = game.board
        winner_mark = self._get_board_winner(board)
        
        if winner_mark == Board.PLAYER_X:
            game.state = GameState.WIN
            game.winner_uuid = game.player_x_uuid
            return True, 'X', game.player_x_uuid
        elif winner_mark == Board.PLAYER_O:
            game.state = GameState.WIN
            game.winner_uuid = game.player_o_uuid
            return True, 'O', game.player_o_uuid
        elif board.is_full():
            game.state = GameState.DRAW
            return True, 'draw', None
        
        return False, None, None
