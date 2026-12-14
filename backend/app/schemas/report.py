from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
class ReportCreate(BaseModel):
    lake_id: Optional[int] = None
    latitude: float
    longitude: float
    title: Optional[str] = None
    description: Optional[str] = None
class ReportOut(BaseModel):
    id: int
    lake_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    status: str
    created_at: datetime
    class Config:
        from_attributes = True
