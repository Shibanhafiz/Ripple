import httpx, math, os
from datetime import datetime
from shapely.geometry import shape, mapping, MultiPolygon, box
from shapely.ops import unary_union, transform as shp_transform
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.config import settings
from app.models.lake import Lake, LakeBoundary
from app.models.satellite_scene import SatelliteScene
from app.models.water_observation import WaterObservation
from app.models.water_change_feature import WaterChangeFeature
from app.models.encroachment_candidate import EncroachmentCandidate
from app.models.land_use_prediction import LandUsePrediction
from geoalchemy2.shape import from_shape, to_shape

STAC_URL = os.environ.get("STAC_API_URL", "https://earth-search.aws.element84.com/v1")
COLLECTION = "sentinel-2-l2a"
PERIODS = {
    "annual": ("2017-01-01T00:00:00Z/2019-12-31T23:59:59Z", "2022-01-01T00:00:00Z/2024-12-31T23:59:59Z"),
    "pre_post_monsoon": ("2023-03-01T00:00:00Z/2023-05-31T23:59:59Z", "2023-09-01T00:00:00Z/2023-11-30T23:59:59Z"),
    "post_monsoon_yearly": ("2019-10-01T00:00:00Z/2019-11-30T23:59:59Z", "2024-10-01T00:00:00Z/2024-11-30T23:59:59Z"),
    "pre_monsoon_yearly": ("2019-03-01T00:00:00Z/2019-05-31T23:59:59Z", "2024-03-01T00:00:00Z/2024-05-31T23:59:59Z"),
}
GRID = 256
BANDS = ["blue","green","red","nir","swir1","swir2"]

def _search(client, bbox, period):
    body = {"collections":[COLLECTION], "bbox":list(bbox), "datetime":period,
            "limit":30, "query":{"eo:cloud_cover":{"lt":25}}}
    r = client.post(f"{STAC_URL}/search", json=body, timeout=60)
    r.raise_for_status()
    feats = r.json().get("features", [])
    if not feats:
        body["query"]["eo:cloud_cover"]["lt"] = 60
        r = client.post(f"{STAC_URL}/search", json=body, timeout=60)
        r.raise_for_status()
        feats = r.json().get("features", [])
    if not feats:
        return None
    return min(feats, key=lambda f: f["properties"].get("eo:cloud_cover", 100))

def _search_many(client, bbox, period, limit=8):
    body = {"collections":[COLLECTION], "bbox":list(bbox), "datetime":period,
            "limit":50, "query":{"eo:cloud_cover":{"lt":25}}}
    r = client.post(f"{STAC_URL}/search", json=body, timeout=60)
    r.raise_for_status()
    feats = r.json().get("features", [])
    if len(feats) < 2:
        body["query"]["eo:cloud_cover"]["lt"] = 60
        r = client.post(f"{STAC_URL}/search", json=body, timeout=60)
        r.raise_for_status()
        feats = r.json().get("features", [])
    return sorted(feats, key=lambda f: f["properties"].get("eo:cloud_cover", 100))[:limit]

def _read_band(href, bbox, grid=GRID):
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(href) as src:
        from rasterio.warp import transform_bounds
        b = transform_bounds("EPSG:4326", src.crs, *bbox)
        w = from_bounds(*b, src.transform)
        w = w.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
        arr = src.read(1, window=w, out_shape=(grid, grid), boundless=True, fill_value=0)
        return arr.astype("float32"), w, src.transform, src.crs

def _grid_transform(href, bbox):
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.warp import transform_bounds
    with rasterio.open(href) as src:
        b = transform_bounds("EPSG:4326", src.crs, *bbox)
        w = from_bounds(*b, src.transform).intersection(rasterio.windows.Window(0,0,src.width,src.height))
        return src.window_transform(w), src.crs

def _scene_arrays(feature, bbox):
    assets = feature["assets"]
    green_href = assets["green"]["href"]
    transform, crs = _grid_transform(green_href, bbox)
    data = {}
    for key, asset_key in [("blue","blue"),("green","green"),("red","red"),("nir","nir"),("swir1","swir16"),("swir2","swir22")]:
        if asset_key not in assets: continue
        arr, _, _, _ = _read_band(assets[asset_key]["href"], bbox)
        arr[arr <= 0] = float("nan")
        data[key] = arr
    cloud = None
    if "scl" in assets:
        scl, _, _, _ = _read_band(assets["scl"]["href"], bbox)
        cloud = ((scl >= 8) & (scl <= 11)) | (scl == 3)
    elif "cloud" in assets:
        cl, _, _, _ = _read_band(assets["cloud"]["href"], bbox)
        cloud = cl > 0
    return data, cloud, transform, crs

def _ratio(a, b):
    den = a + b
    out = den.copy()
    valid = (den != 0) & (a == a) & (b == b)
    out[~valid] = float("nan")
    out[valid] = (a[valid] - b[valid]) / den[valid]
    return out

def _water_geoms(data, cloud, transform, crs, threshold):
    from pyproj import Transformer
    from rasterio.features import shapes as raster_shapes
    g, s1 = data["green"], data["swir1"]
    mndwi = _ratio(g, s1)
    valid = (mndwi == mndwi)
    if cloud is not None:
        valid &= ~cloud
    water = (valid & (mndwi >= threshold)).astype("uint8")
    to4326 = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform
    to32643 = Transformer.from_crs(crs, "EPSG:32643", always_xy=True).transform
    geoms4326, geoms32643 = [], []
    for geom_dict, val in raster_shapes(water, transform=transform):
        if val != 1: continue
        g = shape(geom_dict)
        if not g.is_valid: g = g.buffer(0)
        if g.is_empty: continue
        g43 = shp_transform(to32643, g)
        if g43.area < 100: continue
        geoms32643.append(g43)
        geoms4326.append(shp_transform(to4326, g))
    if not geoms32643:
        return None, None, 0.0
    return unary_union(geoms32643), unary_union(geoms4326), sum(g.area for g in geoms32643)/10000

def _to_multipolygon(g):
    if g.geom_type == "Polygon": return MultiPolygon([g])
    return g

def analyze_lake(db: Session, lake_id: int, period: str = "annual"):
    from pyproj import Transformer
    if period not in PERIODS:
        period = "annual"
    t1_range, t2_range = PERIODS[period]
    lake = db.get(Lake, lake_id)
    if not lake:
        return {"status":"not_found", "message":"Lake not found"}
    boundary = db.query(LakeBoundary).filter(LakeBoundary.lake_id==lake_id).first()
    if not boundary:
        return {"status":"unavailable_data", "message":"No lake boundary available for analysis"}
    bbox = to_shape(boundary.geom).bounds
    base_threshold = settings.MNDWI_WATER_THRESHOLD
    thresholds = [base_threshold, 0.05, -0.05, -0.15]
    def extract(data, cloud, tr, crs):
        for mask in (cloud, None):
            if mask is not None and cloud is None:
                continue
            for th in thresholds:
                result = _water_geoms(data, mask, tr, crs, th)
                if result[0] is not None and result[2] >= 1.0:
                    return result, th
        return (None, None, 0.0), base_threshold
    def pick(candidates):
        for f in candidates:
            try:
                d, c, tr, crs = _scene_arrays(f, bbox)
                result, th = extract(d, c, tr, crs)
                if result[0] is not None:
                    return f, result, th, tr, crs, d, c
            except Exception:
                continue
        return None, (None, None, 0.0), base_threshold, None, None, None, None
    try:
        with httpx.Client() as client:
            scenes1 = _search_many(client, bbox, t1_range)
            scenes2 = _search_many(client, bbox, t2_range)
    except Exception as exc:
        return {"status":"failed", "message":f"Imagery retrieval failed: {type(exc).__name__}: {exc}"}
    if not scenes1 or not scenes2:
        return {"status":"unavailable_data", "message":"No Sentinel-2 scenes available for the configured periods"}
    f1, (u1, w1, a1), th1, tr1, crs1, d1, c1 = pick(scenes1)
    f2, (u2, w2, a2), th2, tr2, crs2, d2, c2 = pick(scenes2)
    if u1 is None or u2 is None:
        return {"status":"unavailable_data", "message":"Water extraction produced no valid pixels"}
    threshold = max(th1, th2)
    loss = u1.difference(u2); gain = u2.difference(u1); persistent = u1.intersection(u2)
    def to4326(g):
        t = Transformer.from_crs("EPSG:32643", "EPSG:4326", always_xy=True).transform
        return shp_transform(t, g)
    def polygons_only(g):
        if g is None or g.is_empty:
            return None
        if g.geom_type == "Polygon":
            return MultiPolygon([g])
        if g.geom_type == "MultiPolygon":
            return g
        if g.geom_type == "GeometryCollection":
            polys = []
            for part in g.geoms:
                p = polygons_only(part)
                if p:
                    polys.extend(p.geoms)
            return MultiPolygon(polys) if polys else None
        return None
    # replace previous demo analysis for this lake
    for model in (WaterChangeFeature, WaterObservation, SatelliteScene, EncroachmentCandidate):
        db.query(model).filter(model.lake_id==lake_id).delete(synchronize_session=False)
    db.flush()
    scenes = []
    for f, tag in [(f1,"T1"),(f2,"T2")]:
        dt = datetime.fromisoformat(f["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None)
        sc = SatelliteScene(lake_id=lake_id, scene_id=f["id"], satellite="Sentinel-2 L2A",
            acquisition_date=dt, cloud_percentage=float(f["properties"].get("eo:cloud_cover",0)),
            data_quality="good" if f["properties"].get("eo:cloud_cover",0)<15 else "fair",
            file_path=f["assets"].get("green",{}).get("href"), is_demo=False)
        db.add(sc); scenes.append(sc)
    db.flush()
    for (f, area, tag, th) in [(f1,a1,"T1",th1),(f2,a2,"T2",th2)]:
        dt = datetime.fromisoformat(f["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None)
        db.add(WaterObservation(lake_id=lake_id, scene_id=f["id"], acquisition_date=dt,
            satellite="Sentinel-2 L2A", cloud_percentage=float(f["properties"].get("eo:cloud_cover",0)),
            water_area_ha=round(area,2), mndwi_threshold=th, data_quality="good",
            processing_status="completed", is_demo=False))
    for name, geom43 in [("t1_water",u1),("t2_water",u2),("loss",loss),("gain",gain),("persistent",persistent)]:
        g = polygons_only(to4326(geom43))
        if not g or g.is_empty: continue
        db.add(WaterChangeFeature(lake_id=lake_id, change_type=name, geom=from_shape(g, srid=4326),
            area_ha=round(geom43.area/10000,2),
            t1_date=datetime.fromisoformat(f1["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None),
            t2_date=datetime.fromisoformat(f2["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None)))
    db.flush()
    loss_feature = db.query(WaterChangeFeature).filter(
        WaterChangeFeature.lake_id == lake_id,
        WaterChangeFeature.change_type == "loss").first()

    # ML-assisted candidate detection: classify each significant loss polygon
    # using T2 spectral features from the trained/experimental Random Forest.
    import numpy as np
    from rasterio.features import geometry_mask
    from app.services.ml import predict as ml_predict
    from app.models.land_use_prediction import LandUsePrediction
    from app.models.ml_model import MLModel
    model_row = db.query(MLModel).order_by(MLModel.created_at.desc()).first()
    version = model_row.version if model_row and model_row.status in ("trained", "experimental") else None
    priority = {"builtup": 1.0, "baresoil": 0.7, "vegetation": 0.5, "other": 0.2, "water": 0.0}
    loss_polys = list(loss.geoms) if loss.geom_type == "MultiPolygon" else [loss]
    loss_polys = sorted([p for p in loss_polys if not p.is_empty and p.area / 10000 >= 1.0],
                        key=lambda p: p.area, reverse=True)[:10]
    for poly in loss_polys:
        to_scene_crs = Transformer.from_crs("EPSG:32643", crs1, always_xy=True).transform
        poly_scene = shp_transform(to_scene_crs, poly)
        mask = geometry_mask([(mapping(poly_scene), 1)], out_shape=(GRID, GRID), transform=tr1, invert=True)
        def mean_of(arr):
            v = arr[mask & np.isfinite(arr)]
            return float(v.mean()) if v.size else 0.0
        b1 = {k: mean_of(v) for k, v in d1.items()}
        b2 = {k: mean_of(v) for k, v in d2.items()}
        def ratio(a, c):
            den = a + c
            return (a - c) / den if abs(den) > 1e-6 else 0.0
        def idxs(b):
            return {
                "mndwi": ratio(b.get("green", 0), b.get("swir1", 0)),
                "ndvi": ratio(b.get("nir", 0), b.get("red", 0)),
                "ndbi": ratio(b.get("swir1", 0), b.get("nir", 0)),
            }
        i1, i2 = idxs(b1), idxs(b2)
        feats = {k: b2.get(k, 0.0) for k in ("blue","green","red","nir","swir1","swir2")}
        feats["bsi"] = ratio(b2.get("swir1", 0) + b2.get("red", 0), b2.get("nir", 0) + b2.get("blue", 0))
        feats.update({f"{k}_t1": i1[k] for k in ("mndwi","ndvi","ndbi")})
        feats.update({f"{k}_t2": i2[k] for k in ("mndwi","ndvi","ndbi")})
        feats.update(i2)
        out = ml_predict({"model_version": version, "samples": [feats]})["predictions"] if version else []
        if out:
            cls, conf = out[0]["class"], float(out[0]["confidence"])
        else:
            cls, conf = "other", 0.0
        if cls == "water":
            continue
        method = ("RandomForest spectral classification" if version
                  else "Untrained heuristic - ML model unavailable")
        db.add(EncroachmentCandidate(
            lake_id=lake_id,
            change_feature_id=loss_feature.id if loss_feature else None,
            geom=from_shape(_to_multipolygon(to4326(poly)), srid=4326),
            area_ha=round(poly.area / 10000, 2),
            land_use_class=cls,
            model_confidence=round(conf, 3),
            candidate_score=round(conf * priority.get(cls, 0.2), 3),
            supporting_indices_json={k: round(v, 3) for k, v in feats.items()},
            t1_date=datetime.fromisoformat(f1["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None),
            t2_date=datetime.fromisoformat(f2["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None),
            model_version=version or "untrained-heuristic",
            detection_method=method,
            review_status="pending"))
        db.add(LandUsePrediction(
            change_feature_id=loss_feature.id if loss_feature else None,
            predicted_class=cls, confidence=round(conf, 3),
            model_version=version or "untrained-heuristic",
            features_json=feats))

    from app.models.analysis_run import AnalysisRun
    dt1 = datetime.fromisoformat(f1["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None)
    dt2 = datetime.fromisoformat(f2["properties"]["datetime"].replace("Z","+00:00")).replace(tzinfo=None)
    db.add(AnalysisRun(lake_id=lake_id, status="completed",
        t1_scene_id=f1["id"], t2_scene_id=f2["id"], t1_date=dt1, t2_date=dt2,
        threshold=threshold,
        config_json={"period": period, "t1_range": t1_range, "t2_range": t2_range,
                     "effective_thresholds": [th1, th2]},
        started_at=datetime.utcnow(), completed_at=datetime.utcnow(),
        model_version=version or "untrained-heuristic",
        data_quality_warnings=["MNDWI from Sentinel-2 B11 (20 m native); effective resolution 20 m",
                               "Pre/post monsoon comparison includes seasonal water variation"]))
    lake.status="analyzed"; lake.is_demo=False
    db.commit()
    return {"status":"completed", "lake_id":lake_id, "period":period, "t1_area_ha":round(a1,2), "t2_area_ha":round(a2,2),
            "loss_ha":round(loss.area/10000,2), "gain_ha":round(gain.area/10000,2),
            "t1_scene":f1["id"], "t2_scene":f2["id"], "threshold":threshold,
            "t1_threshold":th1, "t2_threshold":th2,
            "ml_model": version or "untrained-heuristic",
            "resolution_note":"MNDWI from B11 (20 m native); effective resolution 20 m"}
