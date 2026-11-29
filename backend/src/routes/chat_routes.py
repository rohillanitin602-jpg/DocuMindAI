from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import chat_controller
from ..models.chat_model import Chat
from ..models.message_model import Message
from ..schemas.chat_schema import AskIn, ChatCreate, ChatOut, MessageOut
from ..utils.db import get_db
from ..utils.security import get_current_user

router = APIRouter(prefix="/api/chats", tags=["chats"])


@router.post("/", response_model=ChatOut, status_code=201)
def create(data: ChatCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    chat = Chat(user_id=user.id, title=(data.title or "New chat")[:200])
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


@router.get("/", response_model=list[ChatOut])
def list_chats(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(Chat).filter(Chat.user_id == user.id).order_by(Chat.id.desc()).all()


@router.get("/{chat_id}", response_model=list[MessageOut])
def messages(chat_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    chat = chat_controller.get_owned_chat(db, user.id, chat_id)
    return db.query(Message).filter(Message.chat_id == chat.id).order_by(Message.id).all()


@router.post("/{chat_id}/ask", response_model=MessageOut)
def ask(chat_id: int, data: AskIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return chat_controller.ask(db, user, chat_id, data.question, data.document_ids)


@router.delete("/{chat_id}", status_code=204)
def delete(chat_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    chat = chat_controller.get_owned_chat(db, user.id, chat_id)
    db.query(Message).filter(Message.chat_id == chat.id).delete()
    db.delete(chat)
    db.commit()
