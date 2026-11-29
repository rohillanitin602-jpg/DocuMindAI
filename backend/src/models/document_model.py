from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from ..utils.db import Base


class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_path = Column(String(500), nullable=False)
    size_bytes = Column(Integer, default=0)
    pages = Column(Integer, default=0)
    chunks = Column(Integer, default=0)
    status = Column(String(20), default="pending")  # pending|processing|ready|failed
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
