from datetime import datetime
from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    filename: str
    file_type: str
    size_bytes: int
    pages: int
    chunks: int
    status: str
    error: str | None = None
    created_at: datetime
    model_config = {"from_attributes": True}
