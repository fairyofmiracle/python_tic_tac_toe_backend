"""Репозиторий для работы с играми."""

from typing import Optional, List, Tuple

from sqlalchemy import or_
from sqlalchemy.orm import Session

from domain.model import Game
from domain.model.game import GameState
from datasource.model.models import GameEntity, UserEntity
from datasource.mapper.game_mapper import map_to_entity, map_to_domain


class GameRepository:

    def __init__(self, session: Session):
        self.session = session
    
    def save(self, game: Game) -> None:
        from domain.model.game import GameState
        entity = self.session.query(GameEntity).filter_by(uuid=game.uuid).first()
        if entity:
            entity.board = game.board.cells
            entity.state = game.state.value if isinstance(game.state, GameState) else game.state
            entity.player_x_uuid = game.player_x_uuid
            entity.player_o_uuid = game.player_o_uuid
            entity.current_turn_uuid = game.current_turn_uuid
            entity.winner_uuid = game.winner_uuid
            entity.is_vs_computer = game.is_vs_computer
            if game.created_at is not None:
                entity.created_at = game.created_at
        else:
            entity = map_to_entity(game)
            self.session.add(entity)
        
        self.session.commit()
    
    def get(self, uuid: str) -> Optional[Game]:
        entity = self.session.query(GameEntity).filter_by(uuid=uuid).first()
        if entity:
            return map_to_domain(entity)
        return None

    def get_all_available(self) -> List[Game]:
        entities = self.session.query(GameEntity).filter_by(
            state=GameState.WAITING.value,
            is_vs_computer=False
        ).all()
        return [map_to_domain(e) for e in entities]

    def get_completed_by_user_uuid(self, user_uuid: str) -> List[Game]:
        """
        Все завершённые игры пользователя.
        Игра считается завершённой, если state = WIN (победа) или DRAW (ничья).
        Учитываются только игры, где пользователь участвовал (player_x или player_o).
        """
        completed_states = [GameState.WIN.value, GameState.DRAW.value]
        entities = (
            self.session.query(GameEntity)
            .filter(
                or_(
                    GameEntity.player_x_uuid == user_uuid,
                    GameEntity.player_o_uuid == user_uuid,
                ),
                GameEntity.state.in_(completed_states),
            )
            .all()
        )
        return [map_to_domain(e) for e in entities]

    def get_top_players_by_win_ratio(self, n: int) -> List[Tuple[str, str, float]]:
        """
        Топ N игроков по соотношению побед: победы / (поражения + ничьи).
        Учитываются только завершённые игры (state = win или draw).
        Возвращает список кортежей (user_uuid, login, win_ratio), отсортированный по ratio по убыванию.
        """
        completed_states = [GameState.WIN.value, GameState.DRAW.value]
        entities = (
            self.session.query(GameEntity)
            .filter(GameEntity.state.in_(completed_states))
            .all()
        )
        # По каждому участнику (player_x или player_o) считаем победы и поражения+ничьи
        stats = {}  # user_uuid -> (wins, losses_plus_draws)
        for e in entities:
            for user_uuid in (e.player_x_uuid, e.player_o_uuid):
                if user_uuid is None:
                    continue
                uid = str(user_uuid)
                if uid not in stats:
                    stats[uid] = [0, 0]
                wins, losses_draws = stats[uid]
                if e.state == GameState.WIN.value and e.winner_uuid == user_uuid:
                    stats[uid] = [wins + 1, losses_draws]
                else:
                    stats[uid] = [wins, losses_draws + 1]

        # ratio = wins / (losses + draws); при нуле в знаменателе берём ratio = wins
        ratios = []
        for uid, (wins, losses_draws) in stats.items():
            denom = max(1, losses_draws)
            ratio = wins / denom
            ratios.append((uid, ratio))

        ratios.sort(key=lambda x: x[1], reverse=True)
        top_n = ratios[:n]
        if not top_n:
            return []

        top_uuids = [uid for uid, _ in top_n]
        users = (
            self.session.query(UserEntity)
            .filter(UserEntity.uuid.in_(top_uuids))
            .all()
        )
        login_by_uuid = {str(u.uuid): u.login for u in users}

        return [
            (uid, login_by_uuid.get(uid, ""), ratio)
            for uid, ratio in top_n
        ]
