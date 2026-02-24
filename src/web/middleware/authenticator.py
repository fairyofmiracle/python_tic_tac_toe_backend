from flask import request, jsonify, current_app
from functools import wraps


def authenticated_only(f):
    """
    Проверка авторизации по заголовку Authorization: Bearer <accessToken>.
    При успехе в request.user_uuid записывается UUID пользователя.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Unauthorized'}), 401

        token = auth_header[7:].strip()  # после "Bearer "
        if not token:
            return jsonify({'error': 'Unauthorized'}), 401

        container = current_app.config['DI_CONTAINER']
        user_uuid = container.auth_service.get_user_uuid_from_access_token(token)
        if not user_uuid:
            return jsonify({'error': 'Unauthorized'}), 401

        request.user_uuid = user_uuid
        return f(*args, **kwargs)

    return decorated
