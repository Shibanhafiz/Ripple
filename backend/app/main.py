from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.api import auth, lakes, observations, changes, encroachments, ml, reports, officer, overview, analyze
init_db()
app = FastAPI(title="Ripple - Lake Monitoring & Encroachment Detection", version="0.1.0", description="Satellite-based lake monitoring and ML-assisted encroachment candidate detection for Karnataka, India.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
for r, p in [(auth.router,"/auth"),(lakes.router,"/lakes"),(observations.router,"/lakes"),(changes.router,"/lakes"),(analyze.router,"/lakes"),(encroachments.router,"/encroachments"),(ml.router,"/ml"),(reports.router,"/reports"),(officer.router,"/officer"),(overview.router,"")]:
    app.include_router(r, prefix=p)
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/")
def root(): return {"name": settings.APP_NAME, "version": "0.1.0", "env": settings.APP_ENV}
