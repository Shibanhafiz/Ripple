from pydantic import BaseModel
from typing import Optional
from datetime import datetime
class EncroachmentCandidateOut(BaseModel):
    id: int
    lake_id: int
    land_use_class: str
    model_confidence: Optional[float] = None
    candidate_score: Optional[float] = None
    area_ha: Optional[float] = None
    t1_date: Optional[datetime] = None
    t2_date: Optional[datetime] = None
    model_version: Optional[str] = None
    detection_method: Optional[str] = None
    supporting_indices_json: Optional[dict] = None
    review_status: str
    officer_notes: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True
class ReviewRequest(BaseModel):
    decision: str
    notes: Optional[str] = None
