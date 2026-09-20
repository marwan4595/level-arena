from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.database import Base

class UserDb(Base):
    __tablename__ = "users"
    
    user_id: Mapped[str] = mapped_column(String, primary_key=True)
    username: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    
    def user_info(self):
        return {
            "user_id": self.user_id,
            "username": self.username,
            "score": self.score
        }
    
class UserSessionDb(Base):
    __tablename__ = "user_sessions"
    
    token: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.user_id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    
class GameMapDb(Base):
    __tablename__ = "game_maps"
    
    map_id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    tmx_path: Mapped[str | None] = mapped_column(String, nullable=True)
    creator_user_id: Mapped[str | None] = mapped_column(String, ForeignKey("users.user_id"), nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    map_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    def map_info(self):
        return {
            "map_id": self.map_id,
            "name": self.name,
            "tmx_path": self.tmx_path,
            "creator_user_id": self.creator_user_id,
            "is_public": self.is_public,
            "width": self.width,
            "height": self.height,
            "map_data": self.map_data,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
class MonsterTypeDb(Base):
    __tablename__ = "monster_types"
    
    monster_type_id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    base_hp: Mapped[int] = mapped_column(Integer, nullable=False)
    base_damage: Mapped[int] = mapped_column(Integer, nullable=False)
    speed: Mapped[float] = mapped_column(Float, nullable=False)
    score_value: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    
    def monster_type_info(self):
        return {
            "monster_type_id": self.monster_type_id,
            "name": self.name,
            "base_hp": self.base_hp,
            "base_damage": self.base_damage,
            "speed": self.speed,
            "score_value": self.score_value,
            "created_at": self.created_at
        }
    
class MatchDb(Base):
    __tablename__ = "matches"
    
    match_id: Mapped[str] = mapped_column(String, primary_key=True)
    owner_user_id: Mapped[str] = mapped_column(String, ForeignKey("users.user_id"), nullable=False)
    map_id: Mapped[str | None] = mapped_column(String, ForeignKey("game_maps.map_id"), nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    max_players: Mapped[int] = mapped_column(Integer, default=2)
    status: Mapped[str] = mapped_column(String, default="waiting")
    seed: Mapped[int] = mapped_column(Integer, nullable=False)
    started: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_reason: Mapped[str | None] = mapped_column(String, nullable=True)
    is_saved: Mapped[bool] = mapped_column(Boolean, default=False)
    saved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    score_committed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    
    def saved_match_info(self):
        return {
            "match_id": self.match_id,
            "owner_user_id": self.owner_user_id,
            "map_id": self.map_id,
            "is_public": self.is_public,
            "max_players": self.max_players,
            "status": self.status,
            "seed": self.seed,
            "started": self.started,
            "started_at": None if self.started_at is None else self.started_at.strftime("%Y-%m-%d %H:%M:%S"),
            "ended_at": None if self.ended_at is None else self.ended_at.strftime("%Y-%m-%d %H:%M:%S"),
            "end_reason": self.end_reason,
            "is_saved": self.is_saved,
            "saved_at": None if self.saved_at is None else self.saved_at.strftime("%Y-%m-%d %H:%M:%S"),
            "score_committed": self.score_committed,
        }
    
    def is_owner(self, user_id):
        return self.owner_user_id == user_id
    
class MatchPlayerDb(Base):
    __tablename__ = "match_players"
    
    match_id: Mapped[str] = mapped_column(String, ForeignKey("matches.match_id"), primary_key=True, nullable=False)
    player_id: Mapped[str] = mapped_column(String, ForeignKey("users.user_id"), primary_key=True, nullable=False)
    x: Mapped[int] = mapped_column(Integer, default=0)
    y: Mapped[int] = mapped_column(Integer, default=0)
    hp: Mapped[int] = mapped_column(Integer, default=100)
    score: Mapped[int] = mapped_column(Integer, default=0)
    is_alive: Mapped[bool] = mapped_column(Boolean, default=True)
    joined_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    
    
class MonsterInstanceDb(Base):
    __tablename__ = "monster_instances"
    
    monster_instance_id: Mapped[str] = mapped_column(String, primary_key=True)
    match_id: Mapped[str] = mapped_column(String, ForeignKey("matches.match_id"), nullable=False)
    monster_type_id: Mapped[str] = mapped_column(String, ForeignKey("monster_types.monster_type_id"), nullable=False)
    x: Mapped[int] = mapped_column(Integer, nullable=False)
    y: Mapped[int] = mapped_column(Integer, nullable=False)
    current_hp: Mapped[int] = mapped_column(Integer, nullable=False)
    current_state: Mapped[str] = mapped_column(String, nullable=False)
    
class ChatMessageDb(Base):
    __tablename__ = "chat_messages"
    
    message_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    match_id: Mapped[str] = mapped_column(String, ForeignKey("matches.match_id"), nullable=False)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.user_id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    