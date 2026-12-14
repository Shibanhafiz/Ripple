from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.lake import list_lakes as list_lakes_service, get_lake, create_lake, update_lake, lake_stats, lake_list_items
from app.schemas.lake import LakeCreate, LakeUpdate, LakeOut, LakeListItem
from app.api.deps import get_current_user, require_role
router = APIRouter()
@router.get("", response_model=dict)
def list_lakes(q: str | None = Query(None), district: str | None = Query(None), status: str | None = Query(None), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db), user=Depends(get_current_user)):
    objs, total = list_lakes_service(db, q, district, status, page, page_size)
    return {"items": lake_list_items(db, objs), "total": total, "page": page, "page_size": page_size}
@router.get("/{lake_id}", response_model=LakeOut)
def get_lake_endpoint(lake_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    l = get_lake(db, lake_id)
    if not l: raise HTTPException(status_code=404, detail="Lake not found")
    return l
@router.post("", response_model=LakeOut, dependencies=[Depends(require_role("officer","admin"))])
def create_lake_endpoint(data: LakeCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return create_lake(db, data)
@router.put("/{lake_id}", response_model=LakeOut, dependencies=[Depends(require_role("officer","admin"))])
def update_lake_endpoint(lake_id: int, data: LakeUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return update_lake(db, lake_id, data)
@router.get("/stats/summary")
def stats(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return lake_stats(db)
