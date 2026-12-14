from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
class WaterChangeFeatureOut(BaseModel):
    id: int
    change_type: str
    area_ha: Optional[float] = None
    t1_date: Optional[datetime] = None
    t2_date: Optional[datetime] = None
    class Config:
        from_attributes = True
class ChangeSummary(BaseModel):
    historical_water_area_ha: Optional[float] = None
    recent_water_area_ha: Optional[float] = None
    persistent_water_ha: Optional[float] = None
    gross_water_loss_ha: Optional[float] = None
    gross_water_gain_ha: Optional[float] = None
    net_change_ha: Optional[float] = None
