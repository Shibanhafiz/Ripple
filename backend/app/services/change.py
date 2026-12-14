from sqlalchemy.orm import Session
from app.models.water_change_feature import WaterChangeFeature
from app.schemas.change import WaterChangeFeatureOut, ChangeSummary
from sqlalchemy import func
def list_changes(db: Session, lake_id: int):
    return db.query(WaterChangeFeature).filter(WaterChangeFeature.lake_id==lake_id).all()
def summary(db: Session, lake_id: int):
    rows = db.query(WaterChangeFeature.change_type, func.sum(WaterChangeFeature.area_ha)).filter(WaterChangeFeature.lake_id==lake_id).group_by(WaterChangeFeature.change_type).all()
    d = {r[0]: (r[1] or 0) for r in rows}
    return ChangeSummary(
        historical_water_area_ha=None, recent_water_area_ha=None,
        persistent_water_ha=d.get("persistent"), gross_water_loss_ha=d.get("loss"),
        gross_water_gain_ha=d.get("gain"), net_change_ha=((d.get("gain") or 0)-(d.get("loss") or 0)),
    )
