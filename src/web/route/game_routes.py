"""Flask routes для игры."""

import uuid as uuid_module
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app

from web.model import BoardDTO, LeaderboardEntry
from web.mapper import map_to_domain, map_to_dto
from domain.model import Board, Game
from domain.model.game import GameState

from web.middleware.authenticator import authenticated_only

game_bp = Blueprint('game', __name__)


def _normalize_board_from_request(data: dict):
    """
    Извлекает и нормализует поле board из тела запроса.
    Поддерживает ключи 'board', 'Board', 'cells'. Возвращает 3x3 list of int (0,1,2) или None.
    """
    raw = data.get('board') or data.get('Board') or data.get('cells')
    if raw is None or not isinstance(raw, list) or len(raw) != 3:
        return None
    result = []
    for row in raw:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            return None
        try:
            result.append([int(x) if x != '' else 0 for x in row])
        except (TypeError, ValueError):
            return None
    return result


@game_bp.route('/game', methods=['POST'])
@authenticated_only
def create_game():
    """Создание новой игры с пользователем или компьютером."""
    try:
        data = request.get_json() or {}
        vs_computer = data.get('vs_computer', True)
        user_uuid = request.user_uuid
        
        container = current_app.config['DI_CONTAINER']
        repository = container.repository
        
        game_uuid = str(uuid_module.uuid4())
        
        created_at = datetime.utcnow()
        if vs_computer:
            # Игра с компьютером - создаем игру, где игрок X - пользователь
            new_game = Game(
                uuid=game_uuid,
                board=Board(),
                state=GameState.TURN,
                player_x_uuid=user_uuid,
                player_o_uuid=None,
                current_turn_uuid=user_uuid,
                is_vs_computer=True,
                created_at=created_at,
            )
        else:
            # Игра с другим пользователем - создаем игру в состоянии WAITING
            new_game = Game(
                uuid=game_uuid,
                board=Board(),
                state=GameState.WAITING,
                player_x_uuid=user_uuid,
                player_o_uuid=None,
                current_turn_uuid=None,
                is_vs_computer=False,
                created_at=created_at,
            )
        
        repository.save(new_game)
        return jsonify(map_to_dto(new_game).to_dict()), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@game_bp.route('/game/available', methods=['GET'])
@authenticated_only
def get_available_games():
    """Получение списка доступных игр (ожидающих второго игрока)."""
    try:
        container = current_app.config['DI_CONTAINER']
        repository = container.repository
        
        available_games = repository.get_all_available()
        games_data = [map_to_dto(game).to_dict() for game in available_games]
        
        return jsonify({'games': games_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@game_bp.route('/game/history', methods=['GET'])
@authenticated_only
def get_my_completed_games():
    """Все завершённые игры текущего пользователя (победа или ничья). Доступ только для авторизованных."""
    try:
        user_uuid = request.user_uuid
        container = current_app.config['DI_CONTAINER']
        game_service = container.game_service
        completed = game_service.get_completed_games(user_uuid)
        games_data = [map_to_dto(g).to_dict() for g in completed]
        return jsonify({'games': games_data}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@game_bp.route('/game/leaderboard', methods=['GET'])
@authenticated_only
def get_leaderboard():
    """Топ N игроков по соотношению побед. Параметр top=N (по умолчанию 10). Только для авторизованных."""
    try:
        n = request.args.get('top', 10, type=int)
        if n < 1:
            n = 1
        if n > 100:
            n = 100
        container = current_app.config['DI_CONTAINER']
        game_service = container.game_service
        raw = game_service.get_top_players(n)
        players = [LeaderboardEntry(uuid=u, login=login, win_ratio=ratio) for u, login, ratio in raw]
        return jsonify({'players': [p.to_dict() for p in players]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@game_bp.route('/game/<game_uuid>/join', methods=['POST'])
@authenticated_only
def join_game(game_uuid):
    """Присоединение пользователя к игре."""
    try:
        user_uuid = request.user_uuid
        
        container = current_app.config['DI_CONTAINER']
        repository = container.repository
        
        game = repository.get(game_uuid)
        
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        
        if game.state != GameState.WAITING:
            return jsonify({'error': 'Game is not available for joining'}), 400
        
        if game.player_x_uuid == user_uuid:
            return jsonify({'error': 'You are already in this game'}), 400
        
        if game.player_o_uuid:
            return jsonify({'error': 'Game already has two players'}), 400
        
        # Присоединяем второго игрока
        game.player_o_uuid = user_uuid
        game.current_turn_uuid = game.player_x_uuid  # Первый ход у игрока X
        game.state = GameState.TURN
        
        repository.save(game)
        return jsonify(map_to_dto(game).to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@game_bp.route('/game/<game_uuid>', methods=['GET'])
@authenticated_only
def get_game(game_uuid):
    """Получение текущей игры."""
    try:
        container = current_app.config['DI_CONTAINER']
        repository = container.repository
        
        game = repository.get(game_uuid)
        
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        
        user_uuid = request.user_uuid
        # Проверяем, что пользователь участвует в игре
        if game.player_x_uuid != user_uuid and game.player_o_uuid != user_uuid:
            return jsonify({'error': 'You are not a participant of this game'}), 403
        
        game_over = game.state in [GameState.WIN, GameState.DRAW]
        winner = game.winner_uuid if game.state == GameState.WIN else None
        
        return jsonify(map_to_dto(game, game_over=game_over, winner=winner).to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@game_bp.route('/game/<game_uuid>', methods=['POST'])
@authenticated_only
def game_move(game_uuid):
    """Обновление игры (ход игрока)."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        input_board_cells = _normalize_board_from_request(data)
        if not input_board_cells:
            return jsonify({
                'error': 'board must be a 3x3 array of numbers (0=empty, 1=X, 2=O). Use key "board".'
            }), 400

        user_uuid = request.user_uuid
        
        container = current_app.config['DI_CONTAINER']
        service = container.service
        repository = container.repository

        existing_game = repository.get(game_uuid)
        
        if not existing_game:
            return jsonify({'error': 'Game not found'}), 404
        
        # Проверяем, что пользователь участвует в игре
        if existing_game.player_x_uuid != user_uuid and existing_game.player_o_uuid != user_uuid:
            return jsonify({'error': 'You are not a participant of this game'}), 403
        
        # Проверяем, что игра не завершена
        if existing_game.state in [GameState.WIN, GameState.DRAW]:
            return jsonify({'error': 'Game is already finished'}), 400
        
        # Определяем метку игрока
        if existing_game.player_x_uuid == user_uuid:
            player_mark = Board.PLAYER_X
        else:
            player_mark = Board.PLAYER_O
        
        # Проверяем, что сейчас ход этого игрока
        if existing_game.current_turn_uuid != user_uuid:
            return jsonify({'error': 'Not your turn'}), 400

        board_dto = BoardDTO(input_board_cells)
        input_game_state = map_to_domain(game_uuid, board_dto)
        
        # Копируем информацию об игроках из существующей игры
        input_game_state.player_x_uuid = existing_game.player_x_uuid
        input_game_state.player_o_uuid = existing_game.player_o_uuid
        input_game_state.current_turn_uuid = existing_game.current_turn_uuid
        input_game_state.is_vs_computer = existing_game.is_vs_computer
        input_game_state.state = existing_game.state

        # Валидация хода
        if not service.validate_board(existing_game.board, input_game_state.board, player_mark):
             return jsonify({'error': 'Invalid board state: previous moves were modified or multiple moves made'}), 400

        # Для ответа используем нормализованную доску из запроса (гарантированно то, что приняли)
        board_for_response = [list(row) for row in input_board_cells]

        # Проверяем завершение игры
        game_over, winner_mark, winner_uuid = service.check_game_over(input_game_state)
        
        if game_over:
            repository.save(input_game_state)
            winner = winner_uuid if winner_uuid else ('draw' if winner_mark == 'draw' else None)
            result = map_to_dto(input_game_state, game_over=True, winner=winner).to_dict()
            result['board'] = board_for_response
            return jsonify(result)

        # Если игра с компьютером, делаем ход компьютера
        if input_game_state.is_vs_computer:
            # Меняем ход на компьютер
            input_game_state.current_turn_uuid = None  # Компьютер не имеет UUID
            
            next_game_state = service.get_next_move(input_game_state)
            
            # После хода компьютера ход снова у игрока
            next_game_state.current_turn_uuid = input_game_state.player_x_uuid
            
            game_over, winner_mark, winner_uuid = service.check_game_over(next_game_state)
            
            repository.save(next_game_state)
            
            winner = winner_uuid if winner_uuid else ('draw' if winner_mark == 'draw' else None)
            result = map_to_dto(next_game_state, game_over=game_over, winner=winner).to_dict()
            result['board'] = [list(row) for row in next_game_state.board.cells]
            return jsonify(result)
        else:
            # Игра между двумя пользователями - меняем ход
            if input_game_state.current_turn_uuid == input_game_state.player_x_uuid:
                input_game_state.current_turn_uuid = input_game_state.player_o_uuid
            else:
                input_game_state.current_turn_uuid = input_game_state.player_x_uuid
            
            repository.save(input_game_state)
            result = map_to_dto(input_game_state, game_over=False, winner=None).to_dict()
            result['board'] = board_for_response
            return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
