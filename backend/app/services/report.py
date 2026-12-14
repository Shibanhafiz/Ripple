import os, json, uuid
from sqlalchemy.orm import Session
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from app.models.citizen_report import CitizenReport
from app.schemas.report import ReportCreate, ReportOut
from app.core.config import settings
from fastapi import HTTPException, UploadFile

def create_report(db: Session, citizen_id: int | None, files: list[UploadFile], data: ReportCreate):
    paths = []
    os.makedirs(settings.LOCAL_STORAGE_DIR, exist_ok=True)
    for f in files:
        ext = os.path.splitext(f.filename or "")[1][:10]
        name = f"{uuid.uuid4().hex}{ext}"
        p = os.path.join(settings.LOCAL_STORAGE_DIR, name)
        with open(p, "wb") as out:
            out.write(f.file.read())
        paths.append(name)
    geom = from_shape(Point(data.longitude, data.latitude), srid=4326)
    r = CitizenReport(citizen_id=citizen_id, lake_id=data.lake_id, title=data.title, description=data.description, geom=geom, photo_paths_json=paths, status="submitted")
    db.add(r); db.commit(); db.refresh(r)
    return r

def list_reports(db: Session, citizen_id: int | None = None):
    q = db.query(CitizenReport)
    if citizen_id: q = q.filter(CitizenReport.citizen_id==citizen_id)
    return q.order_by(CitizenReport.created_at.desc()).all()

def get_report(db: Session, report_id: int):
    return db.query(CitizenReport).filter(CitizenReport.id==report_id).first()

def generate_lake_pdf(db: Session, lake_id: int) -> str:
    from app.models.lake import Lake
    from app.models.water_observation import WaterObservation
    from app.models.encroachment_candidate import EncroachmentCandidate
    from fpdf import FPDF
    lake = db.get(Lake, lake_id)
    if not lake: raise HTTPException(status_code=404, detail="Lake not found")
    def safe(value):
        return str(value if value is not None else "-").encode("latin-1", "replace").decode("latin-1")
    pdf = FPDF(); pdf.add_page(); pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, safe(f"Ripple Monitoring Report - {lake.name}"), ln=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, safe(f"District: {lake.district} | Taluk: {lake.taluk} | Location: {lake.location}"), ln=1)
    pdf.multi_cell(0, 8, "This report contains preliminary, automated indicators. All detections require verification by authorized officers. Automated ML confidence is not legal proof of encroachment.")
    pdf.ln(4); pdf.set_font("Helvetica", "B", 12); pdf.cell(0, 8, "Satellite Observations", ln=1)
    pdf.set_font("Helvetica", "", 10)
    obs = db.query(WaterObservation).filter(WaterObservation.lake_id==lake_id).order_by(WaterObservation.acquisition_date).all()
    if not obs:
        pdf.cell(0, 8, "No satellite observations available (unavailable data state).", ln=1)
    for o in obs:
        pdf.cell(0, 7, safe(f"{o.acquisition_date} | {o.satellite} | cloud {o.cloud_percentage}% | water {o.water_area_ha} ha | {o.processing_status}"), ln=1)
    pdf.ln(3); pdf.set_font("Helvetica", "B", 12); pdf.cell(0, 8, "Candidate Detections", ln=1)
    pdf.set_font("Helvetica", "", 10)
    cands = db.query(EncroachmentCandidate).filter(EncroachmentCandidate.lake_id==lake_id).all()
    if not cands:
        pdf.cell(0, 8, "No candidate detections recorded.", ln=1)
    for c in cands:
        pdf.cell(0, 7, safe(f"Candidate {c.id}: {c.land_use_class} | {c.area_ha} ha | confidence {c.model_confidence} | {c.review_status}"), ln=1)
    pdf.ln(3); pdf.set_font("Helvetica", "B", 11)
    pdf.multi_cell(0, 8, "Limitations: MNDWI using Sentinel-2 B11 (SWIR1, 20 m native) yields 20 m effective resolution; resampling to 10 m does not create genuine 10 m detail. MNDWI/NDBI are screening indices, not proof of construction or encroachment.")
    os.makedirs(settings.LOCAL_STORAGE_DIR, exist_ok=True)
    path = os.path.join(settings.LOCAL_STORAGE_DIR, f"lake_{lake_id}_report.pdf")
    pdf.output(path)
    return path
