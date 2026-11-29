from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class ChatCreate(BaseModel):
    title: str | None = None


class ChatOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    model_config = {"from_attributes": True}


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    sources: list[dict[str, Any]] | None = None
    created_at: datetime
    model_config = {"from_attributes": True}


class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    document_ids: list[int] | None = None
