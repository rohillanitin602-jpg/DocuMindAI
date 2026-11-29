from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models.chat_model import Chat
from ..models.document_model import Document
from ..models.message_model import Message
from ..services import rag_service


def get_owned_chat(db: Session, user_id: int, chat_id: int) -> Chat:
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == user_id).first()
    if not chat:
        raise HTTPException(404, "Chat not found")
    return chat


def ask(db: Session, user, chat_id: int, question: str, document_ids: list[int] | None):
    chat = get_owned_chat(db, user.id, chat_id)
    if document_ids:  # only keep documents this user actually owns
        owned = {d.id for d in db.query(Document.id).filter(Document.user_id == user.id,
                                                            Document.id.in_(document_ids))}
        document_ids = [i for i in document_ids if i in owned]
        if not document_ids:
            raise HTTPException(404, "Selected documents not found")
    history = [{"role": m.role, "content": m.content}
               for m in db.query(Message).filter(Message.chat_id == chat.id).order_by(Message.id).all()]
    db.add(Message(chat_id=chat.id, role="user", content=question))
    if chat.title == "New chat":
        chat.title = question[:60]
    try:
        hits = rag_service.retrieve(user.id, question, document_ids)
        text = rag_service.answer(question, hits, history)
    except Exception as e:
        hits, text = [], f"Sorry, something went wrong while answering: {str(e)[:200]}"
    seen, sources = set(), []
    for h in hits:
        key = (h["filename"], h["page"])
        if key not in seen:
            seen.add(key)
            sources.append({"filename": h["filename"], "page": h["page"],
                            "document_id": h["document_id"], "snippet": h["text"][:220]})
    msg = Message(chat_id=chat.id, role="assistant", content=text, sources=sources)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg
