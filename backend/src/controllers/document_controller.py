from fastapi import BackgroundTasks, UploadFile
from sqlalchemy.orm import Session

from ..models.document_model import Document
from ..services import document_service


async def upload(db: Session, user, files: list[UploadFile], bg: BackgroundTasks):
    docs = []
    for f in files:
        doc = await document_service.save_upload(db, user.id, f)
        bg.add_task(document_service.process_document, doc.id)
        docs.append(doc)
    return docs


def list_docs(db: Session, user):
    return db.query(Document).filter(Document.user_id == user.id).order_by(Document.created_at.desc()).all()


def retry(db: Session, user, doc_id: int, bg: BackgroundTasks):
    doc = document_service.get_owned(db, user.id, doc_id)
    doc.status = "pending"
    db.commit()
    bg.add_task(document_service.process_document, doc.id)
    return doc
