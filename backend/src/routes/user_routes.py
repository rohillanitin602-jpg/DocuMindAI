from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import user_controller
from ..schemas.user_schema import LoginIn, RegisterIn, TokenOut, UserOut
from ..utils.db import get_db
from ..utils.security import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    return user_controller.register(db, data)


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    return user_controller.login(db, data)


@router.get("/me", response_model=UserOut)
def me(user=Depends(get_current_user)):
    return user


@router.post("/logout")
def logout(user=Depends(get_current_user)):
    return {"message": "Logged out"}  # JWT is stateless; client discards the token
