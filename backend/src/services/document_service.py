import os
import uuid

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..models.document_model import Document
from ..utils.db import SessionLocal
from ..utils.settings import settings
from . import ingestion_service, rag_service

ALLOWED = {"pdf", "png", "jpg", "jpeg", "webp", "txt", "docx"}


def get_owned(db: Session, user_id: int, doc_id: int) -> Document:
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == user_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    return doc


async def save_upload(db: Session, user_id: int, file: UploadFile) -> Document:
    ext = (file.filename or "").rsplit(".", 1)[-1].lower() if "." in (file.filename or "") else ""
    if ext not in ALLOWED:
        raise HTTPException(400, f"Unsupported file type '.{ext}'. Allowed: {', '.join(sorted(ALLOWED))}")
    data = await file.read()
    if len(data) > settings.MAX_FILE_MB * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.MAX_FILE_MB} MB")
    user_dir = os.path.join(settings.UPLOAD_DIR, str(user_id))
    os.makedirs(user_dir, exist_ok=True)
    path = os.path.join(user_dir, f"{uuid.uuid4().hex}.{ext}")  # random name, never user-controlled
    with open(path, "wb") as f:
        f.write(data)
    doc = Document(user_id=user_id, filename=os.path.basename(file.filename), file_type=ext,
                   file_path=path, size_bytes=len(data), status="pending")
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def process_document(doc_id: int):
    """Runs in background: pending -> processing -> ready/failed."""
    db = SessionLocal()
    try:
        doc = db.get(Document, doc_id)
        if not doc:
            return
        doc.status, doc.error = "processing", None
        db.commit()
        try:
            pages = ingestion_service.extract_pages(doc.file_path, doc.file_type)
            chunks = ingestion_service.build_chunks(pages)
            if not chunks:
                raise ValueError("No readable text found in this file")
            try:
                rag_service.delete_document_vectors(doc.user_id, doc.id)
            except Exception:
                pass
            doc.pages = len(pages)
            doc.chunks = rag_service.add_chunks(doc.user_id, doc.id, doc.filename, chunks)
            doc.status = "ready"
        except Exception as e:
            doc.status, doc.error = "failed", str(e)[:500]
        db.commit()
    finally:
        db.close()


def delete_document(db: Session, user_id: int, doc_id: int):
    doc = get_owned(db, user_id, doc_id)
    try:
        rag_service.delete_document_vectors(user_id, doc.id)
    except Exception:
        pass
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)
    db.delete(doc)
    db.commit()
