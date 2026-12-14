from fastapi import APIRouter, Depends, Query
from fastapi import HTTPException
from sqlalchemy.orm import Session
from geoalchemy2.shape import to_shape
from shapely.geometry import mapping
from app.core.database import get_db
from app.services.encroachment import list_candidates, get_candidate, review_candidate
from app.schemas.encroachment import EncroachmentCandidateOut, ReviewRequest
from app.api.deps import get_current_user, require_role
router = APIRouter()
@router.get("", response_model=list[EncroachmentCandidateOut])
def list_encroachments(lake_id: int | None = Query(None), review_status: str | None = Query(None), min_confidence: float | None = Query(None), db: Session = Depends(get_db), user=Depends(get_current_user)):
    return list_candidates(db, lake_id, review_status, min_confidence)
@router.get("/geojson")
def candidates_geojson(db: Session = Depends(get_db), user=Depends(get_current_user)):
    feats = []
    for c in list_candidates(db):
        if c.geom:
            feats.append({"type":"Feature","geometry":mapping(to_shape(c.geom)),"properties":{"id":c.id,"lake_id":c.lake_id,"class":c.land_use_class,"confidence":c.model_confidence,"area_ha":c.area_ha,"status":c.review_status}})
    return {"type":"FeatureCollection","features":feats}
@router.get("/{candidate_id}", response_model=EncroachmentCandidateOut)
def get_encroachment(candidate_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    c = get_candidate(db, candidate_id)
    if not c: raise HTTPException(status_code=404, detail="Candidate not found")
    return c
@router.patch("/{candidate_id}/review", response_model=EncroachmentCandidateOut)
def review(candidate_id: int, data: ReviewRequest, db: Session = Depends(get_db), user=Depends(require_role("officer","admin"))):
    return review_candidate(db, candidate_id, data, user.id)

