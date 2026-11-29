from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models.user_model import User
from ..schemas.user_schema import LoginIn, RegisterIn, TokenOut, UserOut
from ..services import auth_service
from ..utils.security import EMAIL_RE, create_token


def register(db: Session, data: RegisterIn) -> TokenOut:
    if not EMAIL_RE.match(data.email):
        raise HTTPException(400, "Invalid email address")
    if db.query(User).filter(User.email == data.email.strip().lower()).first():
        raise HTTPException(409, "Email already registered")
    user = auth_service.create_user(db, data.name, data.email, data.password)
    return TokenOut(access_token=create_token(user.id), user=UserOut.model_validate(user))


def login(db: Session, data: LoginIn) -> TokenOut:
    user = auth_service.authenticate(db, data.email, data.password)
    if not user:
        raise HTTPException(401, "Incorrect email or password")
    return TokenOut(access_token=create_token(user.id), user=UserOut.model_validate(user))
