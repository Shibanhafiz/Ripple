from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from geoalchemy2.shape import to_shape
from shapely.geometry import mapping
from app.core.database import get_db
from app.services.change import list_changes, summary
from app.schemas.change import WaterChangeFeatureOut, ChangeSummary
from app.api.deps import get_current_user
router = APIRouter()
@router.get("/{lake_id}/changes", response_model=list[WaterChangeFeatureOut])
def list_changes_endpoint(lake_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return list_changes(db, lake_id)
@router.get("/{lake_id}/changes/summary", response_model=ChangeSummary)
def changes_summary(lake_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return summary(db, lake_id)
@router.get("/{lake_id}/geojson")
def geojson(lake_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    feats = []
    from app.models.lake import LakeBoundary
    for b in db.query(LakeBoundary).filter(LakeBoundary.lake_id == lake_id).all():
        if b.geom:
            feats.append({"type":"Feature", "geometry": mapping(to_shape(b.geom)),
                          "properties":{"change_type":"boundary", "id":b.id,
                                        "source":b.source, "provenance":b.provenance}})
    for c in list_changes(db, lake_id):
        geom = to_shape(c.geom) if c.geom else None
        feats.append({"type":"Feature","geometry": mapping(geom) if geom else None,
                      "properties":{"change_type":c.change_type,"area_ha":c.area_ha,"id":c.id}})
    return {"type":"FeatureCollection","features":feats}
