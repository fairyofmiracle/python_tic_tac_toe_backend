"""Мапперы для Web слоя."""

from domain.model import Game, Board
from web.model import GameDTO, BoardDTO


def map_to_domain(uuid: str, dto: BoardDTO) -> Game:
    board = Board(dto.cells)
    return Game(uuid, board)


def map_to_dto(
    game: Game,
    game_over: bool = False,
    winner: str = None,
    include_state: bool = True,
) -> GameDTO:
    board_dto = BoardDTO(game.board.cells)
    state_val = None
    if include_state and game.state:
        state_val = game.state.value if hasattr(game.state, 'value') else game.state
    return GameDTO(
        game.uuid,
        board_dto,
        game_over=game_over,
        winner=winner,
        state=state_val,
        player_x_uuid=game.player_x_uuid,
        player_o_uuid=game.player_o_uuid,
        current_turn_uuid=game.current_turn_uuid,
        is_vs_computer=game.is_vs_computer,
        created_at=getattr(game, 'created_at', None),
    )
