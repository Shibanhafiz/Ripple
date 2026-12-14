from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.real_ingest import analyze_lake
from app.api.deps import get_current_user, require_role

router = APIRouter()

@router.post("/{lake_id}/analyze")
def analyze(lake_id: int, period: str = Query("annual", description="annual | pre_post_monsoon | post_monsoon_yearly | pre_monsoon_yearly"), db: Session = Depends(get_db), user=Depends(require_role("officer", "admin"))):
    result = analyze_lake(db, lake_id, period)
    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail="Lake not found")
    return result
