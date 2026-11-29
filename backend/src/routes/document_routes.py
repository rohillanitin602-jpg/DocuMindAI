from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile
from sqlalchemy.orm import Session

from ..controllers import document_controller
from ..schemas.document_schema import DocumentOut
from ..services import document_service
from ..utils.db import get_db
from ..utils.security import get_current_user

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=list[DocumentOut], status_code=201)
async def upload(bg: BackgroundTasks, files: list[UploadFile] = File(...),
                 db: Session = Depends(get_db), user=Depends(get_current_user)):
    return await document_controller.upload(db, user, files, bg)


@router.get("/", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return document_controller.list_docs(db, user)


@router.get("/{doc_id}", response_model=DocumentOut)
def detail(doc_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return document_service.get_owned(db, user.id, doc_id)


@router.get("/{doc_id}/status")
def status(doc_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    d = document_service.get_owned(db, user.id, doc_id)
    return {"id": d.id, "status": d.status, "error": d.error, "pages": d.pages, "chunks": d.chunks}


@router.delete("/{doc_id}", status_code=204)
def delete(doc_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    document_service.delete_document(db, user.id, doc_id)


@router.post("/{doc_id}/retry", response_model=DocumentOut)
def retry(doc_id: int, bg: BackgroundTasks, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return document_controller.retry(db, user, doc_id, bg)
