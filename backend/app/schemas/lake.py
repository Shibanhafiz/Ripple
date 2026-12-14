from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
class LakeBase(BaseModel):
    name: str
    district: Optional[str] = None
    taluk: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = "registered"
class LakeCreate(LakeBase): pass
class LakeUpdate(BaseModel):
    name: Optional[str] = None
    district: Optional[str] = None
    taluk: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None
class LakeOut(LakeBase):
    id: int
    is_demo: bool
    created_at: datetime
    class Config:
        from_attributes = True
class LakeListItem(BaseModel):
    id: int
    name: str
    district: Optional[str] = None
    taluk: Optional[str] = None
    location: Optional[str] = None
    status: str
    baseline_water_area_ha: Optional[float] = None
    latest_water_area_ha: Optional[float] = None
    net_change_ha: Optional[float] = None
    candidate_alerts: int = 0
    is_demo: bool
    class Config:
        from_attributes = True
