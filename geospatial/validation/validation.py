from shapely.geometry import shape, mapping
from shapely.ops import transform as shapely_transform

def is_valid(geom):
    return geom is not None and not geom.is_empty and geom.is_valid

def area_in_crs(geom, src_crs, dst_crs):
    try:
        from pyproj import Transformer
    except ImportError:
        return geom.area
    t = Transformer.from_crs(src_crs, dst_crs, always_xy=True).transform
    return shapely_transform(t, geom).area

def to_wgs84_geojson(geom):
    return mapping(geom)
