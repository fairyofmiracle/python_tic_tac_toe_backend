"""Мапперы между слоями Domain и Datasource."""

from domain.model import Game, Board
from domain.model.game import GameState
from datasource.model.models import GameEntity


def map_to_entity(game: Game) -> GameEntity:
    return GameEntity(
        uuid=game.uuid,
        board=game.board.cells,
        state=game.state.value if isinstance(game.state, GameState) else game.state,
        player_x_uuid=game.player_x_uuid,
        player_o_uuid=game.player_o_uuid,
        current_turn_uuid=game.current_turn_uuid,
        winner_uuid=game.winner_uuid,
        is_vs_computer=game.is_vs_computer,
        created_at=game.created_at,
    )

def map_to_domain(entity: GameEntity) -> Game:
    board = Board(entity.board)
    # Конвертируем строку обратно в GameState enum
    if isinstance(entity.state, str):
        try:
            state = GameState(entity.state)
        except ValueError:
            state = GameState.TURN  # fallback
    else:
        state = entity.state
    
    return Game(
        uuid=str(entity.uuid),
        board=board,
        state=state,
        player_x_uuid=str(entity.player_x_uuid) if entity.player_x_uuid else None,
        player_o_uuid=str(entity.player_o_uuid) if entity.player_o_uuid else None,
        current_turn_uuid=str(entity.current_turn_uuid) if entity.current_turn_uuid else None,
        winner_uuid=str(entity.winner_uuid) if entity.winner_uuid else None,
        is_vs_computer=entity.is_vs_computer,
        created_at=entity.created_at,
    )
