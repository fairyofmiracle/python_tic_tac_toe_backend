from typing import Optional
import uuid
from passlib.hash import pbkdf2_sha256
from domain.model.user import User
from datasource.repository.user_repository import UserRepository

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def create_user(self, login: str, password: str) -> User:
        # Хешируем пароль перед сохранением
        hashed_password = pbkdf2_sha256.hash(password)
        user = User(
            uuid=str(uuid.uuid4()),
            login=login,
            password=hashed_password
        )
        self.user_repository.save(user)
        return user

    def get_by_login(self, login: str) -> Optional[User]:
        return self.user_repository.get_by_login(login)

    def get_by_uuid(self, user_uuid: str) -> Optional[User]:
        return self.user_repository.get_by_uuid(user_uuid)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pbkdf2_sha256.verify(plain_password, hashed_password)
