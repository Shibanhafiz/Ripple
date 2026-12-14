from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.observation import list_observations
from app.schemas.observation import WaterObservationOut
from app.api.deps import get_current_user
router = APIRouter()
@router.get("/{lake_id}/observations", response_model=list[WaterObservationOut])
def list_obs(lake_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return list_observations(db, lake_id)
