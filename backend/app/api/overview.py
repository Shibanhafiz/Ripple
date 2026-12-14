from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.officer import overview
from app.api.deps import get_current_user
router = APIRouter()
@router.get("/overview")
def get_overview(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return overview(db)
