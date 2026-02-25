"""Точка входа в приложение Flask."""

import os
import sys
from datetime import timedelta
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла с явной кодировкой UTF-8
# Указываем путь к .env файлу явно и кодировку
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(dotenv_path=env_path, encoding='utf-8')

# Добавляем текущую директорию в PYTHONPATH, чтобы модули виделись
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from flask_jwt_extended import JWTManager
from di.container import Container
from datasource.database import SessionLocal
from web.module import register_blueprints


def create_app():
    """Создание и конфигурация Flask приложения."""
    app = Flask(__name__)
    
    # Загружаем SECRET_KEY из переменных окружения
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Настройки JWT (секрет и срок жизни токенов)
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', app.config['SECRET_KEY'])
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(
        minutes=int(os.getenv('JWT_ACCESS_EXPIRES_MINUTES', 15))
    )
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(
        days=int(os.getenv('JWT_REFRESH_EXPIRES_DAYS', 30))
    )
    JWTManager(app)
    
    # Инициализация DI контейнера (передаём app для JWT-конфига)
    container = Container(app)
    app.config['DI_CONTAINER'] = container
    
    # Регистрация блюпринтов
    register_blueprints(app)

    # После каждого запроса очищаем сессию БД, чтобы не залипали "битые" транзакции
    @app.teardown_appcontext
    def remove_session(exception=None):
        try:
            SessionLocal.remove()
        except Exception:
            # На всякий случай игнорируем ошибку при удалении сессии,
            # чтобы не ломать приложение в teardown.
            pass
    
    return app


if __name__ == '__main__':
    app = create_app()
    # Получаем порт из переменных окружения или используем 5000 по умолчанию
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    print("=" * 70)
    print("  SERVER STARTED!")
    print("=" * 70)
    print(f"\nServer running on: {host}:{port}")
    print(f"Debug mode: {debug}")
    print("\n" + "=" * 70)
    print("  API ENDPOINTS:")
    print("=" * 70)
    print("\nAuthentication (JWT):")
    print(f"  POST http://localhost:{port}/auth/signup")
    print(f"  POST http://localhost:{port}/auth/login          # body: {{ \"login\", \"password\" }} -> accessToken, refreshToken")
    print(f"  POST http://localhost:{port}/auth/refresh/access  # body: {{ \"refreshToken\" }} (no auth)")
    print(f"  POST http://localhost:{port}/auth/refresh/refresh # body: {{ \"refreshToken\" }}")
    print(f"  GET  http://localhost:{port}/auth/me               # текущий пользователь по Bearer")
    print(f"  GET  http://localhost:{port}/auth/user/<uuid>     # header: Authorization: Bearer <accessToken>")
    print("\nGame:")
    print(f"  POST http://localhost:{port}/game")
    print(f"  GET  http://localhost:{port}/game/available")
    print(f"  GET  http://localhost:{port}/game/history         # завершённые игры (Bearer)")
    print(f"  GET  http://localhost:{port}/game/leaderboard?top=N  # топ N игроков (Bearer)")
    print(f"  POST http://localhost:{port}/game/<uuid>/join")
    print(f"  GET  http://localhost:{port}/game/<uuid>")
    print(f"  POST http://localhost:{port}/game/<uuid>")
    print("\n" + "=" * 70)
    print("Press Ctrl+C to stop the server")
    print("=" * 70 + "\n")
    
    app.run(host=host, port=port, debug=debug)
