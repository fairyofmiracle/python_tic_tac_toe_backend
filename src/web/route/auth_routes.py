from flask import Blueprint, request, jsonify, current_app
from web.model.signup_request import SignupRequest
from web.model.jwt_request import JwtRequest
from web.model.refresh_jwt_request import RefreshJwtRequest
from web.middleware.authenticator import authenticated_only

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        if not data or 'login' not in data or 'password' not in data:
            return jsonify({'error': 'Login and password are required'}), 400
        
        signup_request = SignupRequest(login=data['login'], password=data['password'])
        container = current_app.config['DI_CONTAINER']
        
        if container.auth_service.signup(signup_request):
            return jsonify({'status': 'success'}), 201
        else:
            return jsonify({'error': 'User already exists'}), 409
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Авторизация по логину и паролю (тело JSON). Возвращает accessToken и refreshToken."""
    try:
        data = request.get_json()
        if not data or 'login' not in data or 'password' not in data:
            return jsonify({'error': 'Login and password are required'}), 400

        jwt_request = JwtRequest(login=data['login'], password=data['password'])
        container = current_app.config['DI_CONTAINER']
        jwt_response = container.auth_service.login(jwt_request)

        if jwt_response:
            return jsonify(jwt_response.to_dict()), 200
        return jsonify({'error': 'Unauthorized'}), 401

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/refresh/access', methods=['POST'])
def refresh_access():
    """
    Обновление access-токена по refresh-токену.
    Тело: RefreshJwtRequest { "refreshToken": "..." }. Доступ без авторизации.
    """
    try:
        data = request.get_json() or {}
        refresh_token = data.get('refreshToken') or data.get('refresh_token')
        if not refresh_token:
            return jsonify({'error': 'refreshToken is required'}), 400

        refresh_request = RefreshJwtRequest(refresh_token=refresh_token)
        container = current_app.config['DI_CONTAINER']
        jwt_response = container.auth_service.refresh_access_token(refresh_request.refresh_token)
        if jwt_response:
            return jsonify(jwt_response.to_dict()), 200
        return jsonify({'error': 'Invalid or expired refresh token'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/refresh/refresh', methods=['POST'])
def refresh_refresh():
    """
    Обновление refresh-токена. Тело: RefreshJwtRequest { "refreshToken": "..." }.
    Ответ: JwtResponse (новая пара accessToken + refreshToken).
    """
    try:
        data = request.get_json() or {}
        refresh_token = data.get('refreshToken') or data.get('refresh_token')
        if not refresh_token:
            return jsonify({'error': 'refreshToken is required'}), 400

        refresh_request = RefreshJwtRequest(refresh_token=refresh_token)
        container = current_app.config['DI_CONTAINER']
        jwt_response = container.auth_service.refresh_refresh_token(refresh_request.refresh_token)
        if jwt_response:
            return jsonify(jwt_response.to_dict()), 200
        return jsonify({'error': 'Invalid or expired refresh token'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/me', methods=['GET'])
@authenticated_only
def get_me():
    """Информация о текущем пользователе по accessToken (Authorization: Bearer <token>)."""
    try:
        user_uuid = getattr(request, 'user_uuid', None)
        if not user_uuid:
            return jsonify({'error': 'Unauthorized'}), 401
        container = current_app.config['DI_CONTAINER']
        user = container.user_service.get_by_uuid(user_uuid)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        return jsonify({'uuid': user.uuid, 'login': user.login}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/user/<user_uuid>', methods=['GET'])
@authenticated_only
def get_user(user_uuid):
    """Get user information by UUID."""
    try:
        container = current_app.config['DI_CONTAINER']
        user_service = container.user_service
        
        user = user_service.get_by_uuid(user_uuid)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Возвращаем только публичную информацию (без пароля)
        return jsonify({
            'uuid': user.uuid,
            'login': user.login
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
