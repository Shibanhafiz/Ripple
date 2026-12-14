from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.officer import dashboard, cases, overview
from app.api.deps import get_current_user, require_role
router = APIRouter()
@router.get("/dashboard")
def officer_dashboard(db: Session = Depends(get_db), user=Depends(require_role("officer","admin"))):
    return dashboard(db)
@router.get("/cases")
def officer_cases(db: Session = Depends(get_db), user=Depends(require_role("officer","admin"))):
    return cases(db)
@router.post("/reviews")
def create_review(payload: dict, db: Session = Depends(get_db), user=Depends(require_role("officer","admin"))):
    from app.services.encroachment import review_candidate
    from app.schemas.encroachment import ReviewRequest
    data = ReviewRequest(decision=payload.get("decision","under_review"), notes=payload.get("notes"))
    return review_candidate(db, int(payload["candidate_id"]), data, user.id)
