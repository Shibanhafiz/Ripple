import numpy as np
from shapely.geometry import box, Polygon
from geospatial.indices.indices import mndwi, ndvi, ndbi
from geospatial.processing.water_extraction import extract_water
from geospatial.change_detection.change import change_masks, summarize_areas
from geospatial.vectorization.vectorize import clean_geometry, geometry_to_geojson

def test_mndwi_formula():
    g = np.array([0.8, 0.2, 0.5], dtype=float); s = np.array([0.2, 0.8, 0.5], dtype=float)
    out = mndwi(g, s)
    assert np.isclose(out[0], 0.6) and np.isclose(out[1], -0.6) and np.isclose(out[2], 0.0)

def test_ndvi_ndbi():
    assert np.isclose(ndvi(np.array([0.8]), np.array([0.2]))[0], 0.6)
    assert np.isclose(ndbi(np.array([0.8]), np.array([0.2]))[0], 0.6)

def test_nodata_handling():
    out = mndwi(np.array([-9999.0, 0.6]), np.array([0.2, 0.2]), nodata=-9999)
    assert np.isnan(out[0]) and not np.isnan(out[1])

def test_water_mask_threshold_and_cloud():
    water, idx = extract_water(np.array([0.8]), np.array([0.2]), threshold=0.1)
    assert water[0] == 1
    water2, _ = extract_water(np.array([0.8]), np.array([0.2]), threshold=0.1, cloud_mask=np.array([True]))
    assert water2[0] == 0

def test_loss_gain_persistent_and_areas():
    t1 = np.array([[1,1,0],[1,0,0]], dtype=np.uint8)
    t2 = np.array([[1,0,1],[0,0,0]], dtype=np.uint8)
    m = change_masks(t1, t2)
    assert m["loss"].sum() == 2
    assert m["gain"].sum() == 1
    assert m["persistent"].sum() == 1
    a = summarize_areas(m, 0.01)
    assert a["loss"] == 0.02 and a["gain"] == 0.01

def test_water_gain_only():
    t1 = np.zeros((2,2), dtype=np.uint8)
    t2 = np.ones((2,2), dtype=np.uint8)
    m = change_masks(t1, t2)
    assert m["loss"].sum() == 0 and m["gain"].sum() == 4

def test_geometry_validity():
    invalid = Polygon([(0,0),(2,2),(2,0),(0,2)])
    assert not invalid.is_valid
    cleaned = clean_geometry(invalid)
    assert cleaned is not None and cleaned.is_valid
    assert clean_geometry(box(0,0,1e-9,1e-9), min_area_m2=1) is None

def test_geojson_output():
    g = geometry_to_geojson(box(0,0,1,1))
    assert g["type"] == "Polygon"
