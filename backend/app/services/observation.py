from sqlalchemy.orm import Session
from app.models.water_observation import WaterObservation
from app.models.satellite_scene import SatelliteScene
from fastapi import HTTPException
def list_observations(db: Session, lake_id: int):
    return db.query(WaterObservation).filter(WaterObservation.lake_id==lake_id).order_by(WaterObservation.acquisition_date.desc()).all()
def get_observation(db: Session, lake_id: int, obs_id: int):
    return db.query(WaterObservation).filter(WaterObservation.id==obs_id, WaterObservation.lake_id==lake_id).first()
