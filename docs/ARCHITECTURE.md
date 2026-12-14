# Architecture

## Components

- **Frontend** (`frontend/`): Next.js App Router, React, TypeScript, Tailwind CSS, React Leaflet, Recharts. Client components fetch from the FastAPI backend using a JWT stored in localStorage.
- **Backend** (`backend/`): FastAPI app with SQLAlchemy models, Pydantic schemas, service and repository layers, JWT auth and role-based access.
- **Geospatial engine** (`geospatial/`): reusable Python functions for spectral indices, water extraction, change detection, vectorization, validation and STAC ingestion.
- **ML pipeline** (`ml/`): feature extraction, Random Forest training, evaluation and inference with serialized model bundles.
- **Database** (`database/`): Alembic migrations and a clearly-labeled demo seed script.

## Boundaries

- The frontend never computes statistics locally; all metrics come from backend endpoints.
- Geospatial and ML packages are plain Python libraries with no FastAPI dependency; the backend calls them.
- Officer feedback is stored separately from original model predictions in `officer_reviews`, enabling future training data collection.
- Raster files are never stored in DB rows; references are stored instead.

## Mermaid component diagram

```mermaid
graph TD
  Browser --> NextJS
  NextJS --> FastAPI
  FastAPI --> Services
  Services --> Repos[SQLAlchemy repositories]
  Repos --> PostGIS
  Services --> Geo[geospatial package]
  Services --> ML[ml package]
  Services --> PDF[fpdf reports]
  Geo --> STAC[Sentinel-2 / STAC / GeoTIFF]
  ML --> Artifacts[model artifacts on disk]
```

## States and data quality

Analysis runs support `pending`, `processing`, `completed`, `failed` and `unavailable_data`. Satellite scene identifiers, acquisition dates, cloud percentage, processing configuration, timestamps, model version and data-quality warnings are tracked. DB insertion timestamps are never used as acquisition dates.
