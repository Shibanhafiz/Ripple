from sqlalchemy.orm import Session
from app.models.encroachment_candidate import EncroachmentCandidate
from app.schemas.encroachment import EncroachmentCandidateOut, ReviewRequest
from fastapi import HTTPException
def list_candidates(db: Session, lake_id: int | None = None, review_status: str | None = None, min_confidence: float | None = None):
    q = db.query(EncroachmentCandidate)
    if lake_id: q = q.filter(EncroachmentCandidate.lake_id==lake_id)
    if review_status: q = q.filter(EncroachmentCandidate.review_status==review_status)
    if min_confidence is not None: q = q.filter(EncroachmentCandidate.model_confidence>=min_confidence)
    return q.order_by(EncroachmentCandidate.created_at.desc()).all()
def get_candidate(db: Session, candidate_id: int):
    return db.query(EncroachmentCandidate).filter(EncroachmentCandidate.id==candidate_id).first()
def review_candidate(db: Session, candidate_id: int, data: ReviewRequest, officer_id: int | None):
    c = get_candidate(db, candidate_id)
    if not c: raise HTTPException(status_code=404, detail="Candidate not found")
    c.review_status = data.decision
    c.officer_notes = data.notes
    from app.models.officer_review import OfficerReview
    r = OfficerReview(candidate_id=candidate_id, officer_id=officer_id, decision=data.decision, notes=data.notes)
    db.add(r); db.commit(); db.refresh(c)
    return c
