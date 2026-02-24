"""Контейнер зависимостей."""

from flask import Flask

from datasource.database import SessionLocal, engine, Base
from datasource.repository.game_repository import GameRepository
from datasource.repository.user_repository import UserRepository
from domain.service.game_service import GameService
from domain.service.user_service import UserService
from domain.service.auth_service import AuthService
from domain.service.jwt_provider import JwtProvider


class Container:
    def __init__(self, app: Flask = None):
        Base.metadata.create_all(bind=engine)
        self.session = SessionLocal()

        # Data Layer
        self.game_repository = GameRepository(self.session)
        self.user_repository = UserRepository(self.session)
        self.repository = self.game_repository

        # Domain Layer
        self.user_service = UserService(self.user_repository)
        self.game_service = GameService(self.game_repository)

        # JWT: нужны секрет и сроки жизни из конфига приложения
        if app is not None:
            access_delta = app.config.get("JWT_ACCESS_TOKEN_EXPIRES")
            refresh_delta = app.config.get("JWT_REFRESH_TOKEN_EXPIRES")
            access_sec = int(access_delta.total_seconds()) if access_delta else 900
            refresh_sec = int(refresh_delta.total_seconds()) if refresh_delta else 30 * 86400
            self.jwt_provider = JwtProvider(
                secret_key=app.config["JWT_SECRET_KEY"],
                access_expires_seconds=access_sec,
                refresh_expires_seconds=refresh_sec,
            )
        else:
            # без app (тесты/старый код): заглушка не используется для создания токенов
            self.jwt_provider = JwtProvider(
                secret_key="dev-secret",
                access_expires_seconds=900,
                refresh_expires_seconds=30 * 86400,
            )

        self.auth_service = AuthService(self.user_service, self.jwt_provider)
        self.service = self.game_service
        
