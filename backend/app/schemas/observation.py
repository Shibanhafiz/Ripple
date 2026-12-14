from pydantic import BaseModel
from typing import Optional
from datetime import datetime
class WaterObservationOut(BaseModel):
    id: int
    scene_id: Optional[str] = None
    acquisition_date: Optional[datetime] = None
    satellite: Optional[str] = None
    cloud_percentage: Optional[float] = None
    water_area_ha: Optional[float] = None
    data_quality: Optional[str] = None
    processing_status: str
    is_demo: bool
    class Config:
        from_attributes = True
