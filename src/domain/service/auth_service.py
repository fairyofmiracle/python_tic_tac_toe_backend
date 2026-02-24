from typing import Optional

from domain.service.user_service import UserService
from domain.service.jwt_provider import JwtProvider
from web.model.signup_request import SignupRequest
from web.model.jwt_request import JwtRequest
from web.model.jwt_response import JwtResponse


class AuthService:
    def __init__(self, user_service: UserService, jwt_provider: JwtProvider):
        self.user_service = user_service
        self.jwt_provider = jwt_provider

    def signup(self, request: SignupRequest) -> bool:
        if self.user_service.get_by_login(request.login):
            return False
        self.user_service.create_user(request.login, request.password)
        return True

    def login(self, request: JwtRequest) -> Optional[JwtResponse]:
        """
        Авторизация по логину и паролю. Возвращает пару токенов (access + refresh)
        или None при неверных данных.
        """
        user = self.user_service.get_by_login(request.login)
        if not user or not self.user_service.verify_password(request.password, user.password):
            return None
        access = self.jwt_provider.create_access_token(user)
        refresh = self.jwt_provider.create_refresh_token(user)
        return JwtResponse(type="Bearer", access_token=access, refresh_token=refresh)

    def refresh_access_token(self, refresh_token: str) -> Optional[JwtResponse]:
        """
        Обновление access-токена по refresh-токену.
        Возвращает новую пару токенов (access + refresh) или None при невалидном refresh.
        """
        if not self.jwt_provider.validate_refresh_token(refresh_token):
            return None
        user_uuid = self.jwt_provider.get_uuid_from_token(refresh_token)
        if not user_uuid:
            return None
        user = self.user_service.get_by_uuid(user_uuid)
        if not user:
            return None
        access = self.jwt_provider.create_access_token(user)
        refresh = self.jwt_provider.create_refresh_token(user)
        return JwtResponse(type="Bearer", access_token=access, refresh_token=refresh)

    def refresh_refresh_token(self, refresh_token: str) -> Optional[JwtResponse]:
        """
        Обновление refresh-токена. Принимает старый refresh, возвращает новую пару токенов.
        """
        return self.refresh_access_token(refresh_token)

    def get_user_uuid_from_access_token(self, access_token: str) -> Optional[str]:
        """
        Проверка access-токена и извлечение UUID пользователя.
        Нужно для Bearer-авторизации в middleware (шаг 1.6).
        """
        if not self.jwt_provider.validate_access_token(access_token):
            return None
        return self.jwt_provider.get_uuid_from_token(access_token)
