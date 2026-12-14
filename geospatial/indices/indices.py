import numpy as np
SENTINEL2_BANDS = {"blue":"B02","green":"B03","red":"B04","nir":"B08","swir1":"B11","swir2":"B12"}

def _safe_ratio(a, b, nodata=None):
    a = np.asarray(a, dtype="float32"); b = np.asarray(b, dtype="float32")
    denom = a + b
    out = np.full(a.shape, np.nan, dtype="float32")
    valid = np.isfinite(denom) & (np.abs(denom) > 1e-6)
    if nodata is not None:
        valid &= (a != nodata) & (b != nodata)
    out[valid] = (a[valid] - b[valid]) / denom[valid]
    return out

def mndwi(green, swir1, nodata=None):
    return _safe_ratio(green, swir1, nodata)

def ndvi(nir, red, nodata=None):
    return _safe_ratio(nir, red, nodata)

def ndbi(swir1, nir, nodata=None):
    return _safe_ratio(swir1, nir, nodata)

def bsi(blue, green, red, nir, swir1, swir2, nodata=None):
    b = _safe_ratio((swir1 + red), (nir + blue), nodata)
    return b

def bare_soil_index(blue, nir, swir1, swir2, nodata=None):
    return _safe_ratio(swir2, swir1, nodata) - _safe_ratio(nir, blue, nodata)
