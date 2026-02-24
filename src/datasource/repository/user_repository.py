"""Репозиторий для работы с пользователями."""

from typing import Optional
from sqlalchemy.orm import Session
from domain.model.user import User
from datasource.model.models import UserEntity


class UserRepository:

    def __init__(self, session: Session):
        self.session = session
    
    def save(self, user: User) -> None:
        entity = UserEntity(
            uuid=user.uuid,
            login=user.login,
            password=user.password
        )
        self.session.add(entity)
        self.session.commit()
    
    def get_by_login(self, login: str) -> Optional[User]:
        entity = self.session.query(UserEntity).filter_by(login=login).first()
        if entity:
            return User(
                uuid=str(entity.uuid),
                login=entity.login,
                password=entity.password
            )
        return None

    def get_by_uuid(self, uuid: str) -> Optional[User]:
        entity = self.session.query(UserEntity).filter_by(uuid=uuid).first()
        if entity:
            return User(
                uuid=str(entity.uuid),
                login=entity.login,
                password=entity.password
            )
        return None
