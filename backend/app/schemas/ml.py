from pydantic import BaseModel
from typing import Optional, List, Dict, Any
class ModelStatus(BaseModel):
    trained: bool
    version: Optional[str] = None
    status: str
    message: str
class TrainRequest(BaseModel):
    model_version: Optional[str] = None
    use_example: bool = False
    data_path: Optional[str] = None
class TrainResponse(BaseModel):
    status: str
    model_version: str
    metrics: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
class PredictResponse(BaseModel):
    predictions: List[dict]
    model_version: str
