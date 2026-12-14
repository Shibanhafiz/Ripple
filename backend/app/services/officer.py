from sqlalchemy.orm import Session
from app.models.encroachment_candidate import EncroachmentCandidate
from app.models.officer_review import OfficerReview
from app.models.citizen_report import CitizenReport
from app.models.water_observation import WaterObservation
from app.models.lake import Lake

def dashboard(db: Session):
    return {
        "candidate_cases": db.query(EncroachmentCandidate).filter(EncroachmentCandidate.review_status=="pending").count(),
        "reports": db.query(CitizenReport).count(),
        "lakes_monitored": db.query(Lake).filter(Lake.status=="analyzed").count(),
        "recent_reviews": [{"id": r.id, "candidate_id": r.candidate_id, "decision": r.decision, "created_at": str(r.created_at)} for r in db.query(OfficerReview).order_by(OfficerReview.created_at.desc()).limit(10).all()],
    }

def cases(db: Session):
    from app.schemas.encroachment import EncroachmentCandidateOut
    rows = db.query(EncroachmentCandidate).order_by(EncroachmentCandidate.created_at.desc()).all()
    return [EncroachmentCandidateOut.model_validate(r) for r in rows]

def overview(db: Session):
    total = db.query(Lake).count()
    analyzed = db.query(Lake).filter(Lake.status=="analyzed").count()
    pending = db.query(Lake).filter(Lake.status=="registered").count()
    loss_lakes = db.query(Lake).join(WaterObservation).filter(WaterObservation.processing_status=="completed").distinct().count()
    alerts = db.query(EncroachmentCandidate).filter(EncroachmentCandidate.review_status=="pending").count()
    recent = db.query(WaterObservation).order_by(WaterObservation.acquisition_date.desc()).limit(8).all()
    return {
        "total_lakes": total, "analyzed_lakes": analyzed, "pending_lakes": pending,
        "lakes_with_water_loss": loss_lakes, "candidate_alerts": alerts,
        "recent_activity": [{"id": o.id, "lake_id": o.lake_id, "satellite": o.satellite, "acquisition_date": str(o.acquisition_date), "status": o.processing_status} for o in recent],
    }
