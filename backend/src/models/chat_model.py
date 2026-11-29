from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from ..utils.db import Base


class Chat(Base):
    __tablename__ = "chats"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(200), default="New chat")
    created_at = Column(DateTime, default=datetime.utcnow)
