from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from app.models.lake import Lake, LakeBoundary
from app.models.water_observation import WaterObservation
from app.models.encroachment_candidate import EncroachmentCandidate
from app.schemas.lake import LakeCreate, LakeUpdate, LakeOut, LakeListItem
from fastapi import HTTPException

def list_lakes(db: Session, q: str | None = None, district: str | None = None, status: str | None = None, page: int = 1, page_size: int = 20):
    query = db.query(Lake)
    if q:
        query = query.filter(or_(Lake.name.ilike(f"%{q}%"), Lake.district.ilike(f"%{q}%")))
    if district:
        query = query.filter(Lake.district == district)
    if status:
        query = query.filter(Lake.status == status)
    total = query.count()
    items = query.offset((page-1)*page_size).limit(page_size).all()
    return items, total

def get_lake(db: Session, lake_id: int):
    return db.query(Lake).options(joinedload(Lake.boundaries)).filter(Lake.id==lake_id).first()

def create_lake(db: Session, data: LakeCreate):
    lake = Lake(**data.model_dump())
    db.add(lake); db.commit(); db.refresh(lake)
    return lake

def update_lake(db: Session, lake_id: int, data: LakeUpdate):
    lake = get_lake(db, lake_id)
    if not lake: raise HTTPException(status_code=404, detail="Lake not found")
    for k,v in data.model_dump(exclude_unset=True).items():
        setattr(lake, k, v)
    db.commit(); db.refresh(lake)
    return lake

def lake_stats(db: Session):
    total = db.query(Lake).count()
    completed = db.query(Lake).filter(Lake.status=="analyzed").count()
    pending = db.query(Lake).filter(Lake.status=="registered").count()
    alerts = db.query(EncroachmentCandidate).filter(EncroachmentCandidate.review_status=="pending").count()
    return {"total_lakes": total, "analyzed_lakes": completed, "pending_lakes": pending, "candidate_alerts": alerts}

def lake_list_items(db: Session, lake_objs):
    items = []
    for l in lake_objs:
        latest = db.query(WaterObservation).filter(WaterObservation.lake_id==l.id).order_by(WaterObservation.acquisition_date.desc()).first()
        baseline = db.query(WaterObservation).filter(WaterObservation.lake_id==l.id).order_by(WaterObservation.acquisition_date.asc()).first()
        alerts = db.query(EncroachmentCandidate).filter(EncroachmentCandidate.lake_id==l.id, EncroachmentCandidate.review_status=="pending").count()
        items.append(LakeListItem(
            id=l.id, name=l.name, district=l.district, taluk=l.taluk, location=l.location,
            status=l.status, baseline_water_area_ha=baseline.water_area_ha if baseline else None,
            latest_water_area_ha=latest.water_area_ha if latest else None,
            net_change_ha=(latest.water_area_ha-baseline.water_area_ha) if (latest and latest.water_area_ha and baseline and baseline.water_area_ha) else None,
            candidate_alerts=alerts, is_demo=l.is_demo,
        ))
    return items
