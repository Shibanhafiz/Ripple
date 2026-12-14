from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.auth import ensure_demo_users, register, authenticate
from app.schemas.user import UserCreate, UserLogin, Token, UserOut
from app.models.user import User
from app.api.deps import get_current_user
router = APIRouter()
@router.on_event("startup")
def _startup():
    db = next(get_db()); ensure_demo_users(db); db.close()
@router.post("/register", response_model=UserOut)
def register_user(data: UserCreate, db: Session = Depends(get_db)):
    return register(db, data)
@router.post("/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    return authenticate(db, data)
@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
