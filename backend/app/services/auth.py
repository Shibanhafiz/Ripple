from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User, Role
from app.schemas.user import UserCreate, UserLogin, Token, UserOut
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

def ensure_demo_users(db: Session):
    citizen_role = db.query(Role).filter_by(name="citizen").first()
    officer_role = db.query(Role).filter_by(name="officer").first()
    if not citizen_role:
        citizen_role = Role(name="citizen"); db.add(citizen_role); db.flush()
    if not officer_role:
        officer_role = Role(name="officer"); db.add(officer_role); db.flush()
    db.commit()
    def ensure(email, password, role, full_name):
        u = db.query(User).filter_by(email=email).first()
        if not u:
            u = User(email=email, hashed_password=hash_password(password), full_name=full_name, role=role, is_active=True)
            db.add(u); db.commit()
    ensure("citizen@ripple.app","citizen123",citizen_role,"Demo Citizen")
    ensure("officer@ripple.app","officer123",officer_role,"Demo Officer")

def register(db: Session, data: UserCreate):
    if db.query(User).filter_by(email=data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    role = db.query(Role).filter_by(name=data.role or "citizen").first()
    if not role:
        role = db.query(Role).filter_by(name="citizen").first()
    u = User(email=data.email, hashed_password=hash_password(data.password), full_name=data.full_name, role=role)
    db.add(u); db.commit(); db.refresh(u)
    return u

def authenticate(db: Session, data: UserLogin):
    u = db.query(User).filter_by(email=data.email).first()
    if not u or not verify_password(data.password, u.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": str(u.id), "email": u.email})
    return Token(access_token=token)

