from datetime import datetime
import uuid

from sqlalchemy import Column, String, JSON, ForeignKey, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from datasource.database import Base
from domain.model.game import GameState

class UserEntity(Base):
    __tablename__ = "users"

    uuid = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    login = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)

class GameEntity(Base):
    __tablename__ = "games"

    uuid = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    board = Column(JSON, nullable=False)
    state = Column(String, nullable=False, default=GameState.TURN)
    
    player_x_uuid = Column(UUID(as_uuid=True), ForeignKey("users.uuid"), nullable=True)
    player_o_uuid = Column(UUID(as_uuid=True), ForeignKey("users.uuid"), nullable=True)
    
    current_turn_uuid = Column(UUID(as_uuid=True), ForeignKey("users.uuid"), nullable=True)
    
    winner_uuid = Column(UUID(as_uuid=True), ForeignKey("users.uuid"), nullable=True)

    is_vs_computer = Column(Boolean, nullable=False, default=True)

    created_at = Column(DateTime, nullable=True, default=datetime.utcnow)
