from sqlalchemy.orm import Session
from ..models.user_model import User
from ..utils.security import hash_password, verify_password


def create_user(db: Session, name: str, email: str, password: str) -> User:
    user = User(name=name.strip(), email=email.strip().lower(), password_hash=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.query(User).filter(User.email == email.strip().lower()).first()
    if user and verify_password(password, user.password_hash):
        return user
    return None
