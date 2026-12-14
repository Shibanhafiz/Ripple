from shapely.geometry import shape, mapping

def clean_geometry(geom, min_area_m2=0.0):
    if geom is None or geom.is_empty:
        return None
    if not geom.is_valid:
        geom = geom.buffer(0)
    if geom.area < min_area_m2:
        return None
    return geom

def geometry_to_geojson(geom):
    return mapping(geom)

def pixels_to_geometries(mask, transform, min_area_m2=0.0):
    try:
        from rasterio.features import shapes
    except ImportError:
        return []
    out = []
    for geom_dict, value in shapes(mask.astype("uint8"), mask=1, transform=transform):
        if value != 1:
            continue
        g = clean_geometry(shape(geom_dict), min_area_m2)
        if g:
            out.append(g)
    return out
