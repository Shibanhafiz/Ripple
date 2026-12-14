from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.ml import status as ml_status, train, predict
from app.schemas.ml import ModelStatus, TrainRequest, TrainResponse
from app.api.deps import get_current_user, require_role
router = APIRouter()
@router.get("/status", response_model=ModelStatus)
def ml_status_endpoint(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return ml_status(db)
@router.get("/models")
def ml_models(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(MLModel).order_by(MLModel.created_at.desc()).all()
@router.post("/train", response_model=TrainResponse, dependencies=[Depends(require_role("officer","admin"))])
def ml_train(req: TrainRequest = None, db: Session = Depends(get_db), user=Depends(get_current_user)):
    req = req or TrainRequest()
    return train(db, req.model_version, req.data_path, req.use_example)
@router.post("/predict")
def ml_predict(payload: dict, user=Depends(get_current_user)):
    return predict(payload)
