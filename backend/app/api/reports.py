from fastapi import APIRouter, Depends, UploadFile, File, Form
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.report import create_report, list_reports, get_report, generate_lake_pdf
from app.schemas.report import ReportOut
from app.api.deps import get_current_user
from fastapi.responses import FileResponse
import json
router = APIRouter()
@router.post("", response_model=ReportOut)
def create(lake_id: int | None = Form(None), latitude: float = Form(...), longitude: float = Form(...), title: str | None = Form(None), description: str | None = Form(None), photos: list[UploadFile] = File(default=[]), db: Session = Depends(get_db), user=Depends(get_current_user)):
    from app.schemas.report import ReportCreate
    data = ReportCreate(lake_id=lake_id, latitude=latitude, longitude=longitude, title=title, description=description)
    return create_report(db, user.id, photos, data)
@router.get("", response_model=list[ReportOut])
def list_all(db: Session = Depends(get_db), user=Depends(get_current_user)):
    cid = None if user.role and user.role.name in ("officer","admin") else user.id
    return list_reports(db, cid)
@router.get("/{report_id}", response_model=ReportOut)
def get_one(report_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = get_report(db, report_id)
    if not r: raise HTTPException(status_code=404, detail="Report not found")
    return r
@router.get("/lake/{lake_id}/pdf")
def lake_pdf(lake_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    path = generate_lake_pdf(db, lake_id)
    return FileResponse(path, media_type="application/pdf", filename=f"ripple_lake_{lake_id}_report.pdf")

