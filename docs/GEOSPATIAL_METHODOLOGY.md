# Geospatial Methodology

## Source imagery

Sentinel-2 L2A is the primary source. Band mappings: Blue B02, Green B03, Red B04, NIR B08, SWIR1 B11, SWIR2 B12. The ingestion layer (`geospatial/ingestion/stac.py`) is modular: it reports an unavailable state unless a STAC/CDSE provider is configured with credentials. Local GeoTIFF import is supported for development.

## Spectral indices

- MNDWI = (Green - SWIR1) / (Green + SWIR1)
- NDVI = (NIR - Red) / (NIR + Red)
- NDBI = (SWIR1 - NIR) / (SWIR1 + NIR)
- Bare-soil index from blue, NIR, SWIR1, SWIR2

Safe division returns NaN on zero denominators and no-data values. Cloud and shadow masks exclude pixels from the water mask.

## Resolution limitation

B11 has 20 m native resolution. MNDWI computed with B11 is therefore 20 m effective. Resampling to a 10 m output grid does not create genuine 10 m information. This is stated in the UI, PDF reports and documentation.

## Water extraction

1. Apply cloud/shadow and no-data masks.
2. Compute MNDWI with a configurable threshold (default 0.15, recorded in processing metadata).
3. Generate a binary water mask.
4. Convert raster to vector, clean invalid geometries (`buffer(0)`), drop tiny polygons, validate geometries.
5. Output GeoJSON in WGS84 (EPSG:4326).

## Temporal change detection

- Water loss = T1 minus T2
- Water gain = T2 minus T1
- Persistent water = T1 intersect T2

Areas are computed in EPSG:32643 (UTM zone 43N), appropriate for Karnataka, not in longitude/latitude. Both loss and gain are supported; lakes are not assumed to lose water. Source acquisition dates and processing provenance are preserved.

## Tests

`geospatial/tests` cover index formulas, no-data handling, cloud masking, water masks, loss/gain/persistent logic (including gain-only), geometry validity and GeoJSON output.
