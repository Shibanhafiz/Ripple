import os, sys
from datetime import datetime
from geoalchemy2.shape import from_shape
from shapely.geometry import box, Point, MultiPolygon
from shapely.ops import transform as shp_transform
from pyproj import Transformer
sys.path.insert(0, "/app")
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "backend")))
from app.core.database import SessionLocal, init_db
from app.core.security import hash_password
from app.models.user import User, Role
from app.models.lake import Lake, LakeBoundary
from app.models.satellite_scene import SatelliteScene
from app.models.water_observation import WaterObservation
from app.models.water_change_feature import WaterChangeFeature
from app.models.encroachment_candidate import EncroachmentCandidate
from app.models.ml_model import MLModel

DEMO_LAKES = [
    {"name":"Bellandur Lake","district":"Bengaluru Urban","taluk":"Bengaluru East","location":"Bellandur, Bengaluru","lon":77.66,"lat":12.925,"area":330.0,"loss":62.0,"gain":8.0},
    {"name":"Ulsoor Lake","district":"Bengaluru Urban","taluk":"Bengaluru North","location":"Ulsoor, Bengaluru","lon":77.615,"lat":12.972,"area":45.0,"loss":3.0,"gain":1.5},
    {"name":"Sankey Tank","district":"Bengaluru Urban","taluk":"Bengaluru North","location":"Malleshwaram, Bengaluru","lon":77.575,"lat":13.008,"area":15.0,"loss":0.5,"gain":0.2},
    {"name":"Hebbal Lake","district":"Bengaluru Urban","taluk":"Bengaluru North","location":"Hebbal, Bengaluru","lon":77.585,"lat":13.035,"area":80.0,"loss":12.0,"gain":4.0},
    {"name":"Kempambudhi Lake","district":"Bengaluru Urban","taluk":"Bengaluru South","location":"Chamrajpet, Bengaluru","lon":77.57,"lat":12.945,"area":22.0,"loss":6.0,"gain":0.5},
    {"name":"Doddaballapur Lake","district":"Bengaluru Rural","taluk":"Doddaballapur","location":"Doddaballapur","lon":77.535,"lat":13.34,"area":55.0,"loss":2.0,"gain":9.0},
]

def seed():
    init_db()
    db = SessionLocal()
    citizen_role = db.query(Role).filter_by(name="citizen").first()
    officer_role = db.query(Role).filter_by(name="officer").first()
    if not citizen_role: citizen_role = Role(name="citizen"); db.add(citizen_role); db.flush()
    if not officer_role: officer_role = Role(name="officer"); db.add(officer_role); db.flush()
    for email, pw, name, role in [("citizen@ripple.app","citizen123","Demo Citizen",citizen_role),("officer@ripple.app","officer123","Demo Officer",officer_role)]:
        if not db.query(User).filter_by(email=email).first():
            db.add(User(email=email, hashed_password=hash_password(pw), full_name=name, role=role, is_active=True))
    db.flush()
    if db.query(MLModel).count() == 0:
        db.add(MLModel(name="random_forest", version="0.1.0", model_type="random_forest", status="untrained", metrics_json=None, feature_list_json=None, training_samples=0))
    for d in DEMO_LAKES:
        if db.query(Lake).filter_by(name=d["name"]).first(): continue
        lake = Lake(name=d["name"], district=d["district"], taluk=d["taluk"], location=d["location"], status="analyzed", is_demo=True)
        db.add(lake); db.flush()
        boundary = box(d["lon"]-0.012, d["lat"]-0.010, d["lon"]+0.012, d["lat"]+0.010)
        db.add(LakeBoundary(lake_id=lake.id, geom=from_shape(MultiPolygon([boundary]), srid=4326), source="DEMO synthetic boundary", provenance="DEMONSTRATION DATA - not an official statutory boundary"))
        t1 = datetime(2018, 3, 15); t2 = datetime(2023, 3, 20)
        to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32643", always_xy=True).transform
        def area_ha(g): return round(shp_transform(to_utm, g).area / 10000, 2)
        t1_water = box(d["lon"]-0.008, d["lat"]-0.006, d["lon"]+0.008, d["lat"]+0.006)
        loss_geom = box(d["lon"]-0.008, d["lat"]-0.006, d["lon"]-0.003, d["lat"]+0.006)
        gain_geom = box(d["lon"]+0.008, d["lat"]-0.006, d["lon"]+0.011, d["lat"]-0.003)
        persistent_geom = t1_water.difference(loss_geom)
        t2_water = persistent_geom.union(gain_geom)
        for sid, date, area in [("DEMO_S2_T1", t1, area_ha(t1_water)), ("DEMO_S2_T2", t2, area_ha(t2_water))]:
            db.add(SatelliteScene(lake_id=lake.id, scene_id=sid, satellite="Sentinel-2 (DEMO)", acquisition_date=date, cloud_percentage=5.0, data_quality="demo", is_demo=True))
            db.add(WaterObservation(lake_id=lake.id, scene_id=sid, acquisition_date=date, satellite="Sentinel-2 (DEMO)", cloud_percentage=5.0, water_area_ha=area, data_quality="demo", processing_status="completed", is_demo=True))
        for ctype, geom in [("t1_water", t1_water), ("t2_water", t2_water), ("loss", loss_geom), ("gain", gain_geom), ("persistent", persistent_geom)]:
            db.add(WaterChangeFeature(lake_id=lake.id, change_type=ctype, geom=from_shape(MultiPolygon([geom]) if geom.geom_type=="Polygon" else geom, srid=4326), area_ha=area_ha(geom), t1_date=t1, t2_date=t2))
        if d["loss"] > 10:
            db.add(EncroachmentCandidate(lake_id=lake.id, geom=from_shape(MultiPolygon([loss_geom]), srid=4326), area_ha=round(d["loss"]*0.4,2), land_use_class="builtup", model_confidence=0.62, candidate_score=0.55, supporting_indices_json={"ndbi":0.35,"mndwi":-0.3,"ndvi":0.1}, t1_date=t1, t2_date=t2, model_version="untrained-heuristic", detection_method="DEMO heuristic - requires verification", review_status="pending"))
    db.commit(); db.close()
    print("Demo data seeded (clearly labeled is_demo=True).")

if __name__ == "__main__":
    seed()


