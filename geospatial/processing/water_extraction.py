import numpy as np
from geospatial.indices.indices import mndwi

def cloud_shadow_mask(cloud_band=None, nodata_mask=None):
    if cloud_band is None:
        return np.zeros((1,1), dtype=bool)
    return np.asarray(cloud_band) > 0

def extract_water(green, swir1, threshold=0.15, cloud_mask=None, nodata=None):
    idx = mndwi(green, swir1, nodata)
    valid = np.isfinite(idx)
    water = valid & (idx >= threshold)
    if cloud_mask is not None:
        water &= ~np.asarray(cloud_mask, dtype=bool)
    return water.astype(np.uint8), idx
