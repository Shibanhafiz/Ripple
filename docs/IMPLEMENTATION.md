# Ripple

Satellite-based lake monitoring and ML-assisted encroachment candidate detection for Karnataka, India.

Ripple helps citizens and government officers monitor changes in lake water extent, compare historical and recent satellite observations, detect possible land-use change inside historical lake areas, review candidate encroachment cases, and generate downloadable monitoring reports.

## Important: demo data and limitations

The repository ships with **clearly-labeled demonstration data** (`is_demo=True`, "DEMO" badges in the UI) so the whole application can be explored without satellite credentials. Demo measurements are **synthetic and are not real scientific observations**. When real imagery is unavailable, the API returns honest `unavailable_data` states - no results are fabricated.

Each lake page has an **Analyze with real Sentinel-2** button (officer role) that fetches real public STAC imagery and replaces that lake's synthetic measurements with observed water extents. A lake with a `REAL SENTINEL-2` badge has genuinely observed observations; `DEMO` means synthetic data is still shown. Automated detections are **preliminary indicators** requiring verification by authorized officers. ML confidence is **not legal proof** of encroachment. See `docs/GEOSPATIAL_METHODOLOGY.md` and `docs/ML_METHODOLOGY.md`.

## Architecture

```mermaid
graph TD
  subgraph Frontend[Next.js Frontend]
    UI[Dashboard / Directory / Monitoring / Reports / Officer]
    MAP[Leaflet Maps]
    CHARTS[Recharts]
  end
  subgraph Backend[FastAPI Backend]
    API[REST API + OpenAPI]
    AUTH[JWT Auth + RBAC]
    SVC[Services]
  end
  subgraph Processing[Processing]
    GEO[Geospatial Engine]
    ML[ML Pipeline]
    PDF[PDF Reports]
  end
  subgraph Data[Data]
    DB[(PostgreSQL + PostGIS)]
    SAT[Sentinel-2 / STAC / Local GeoTIFF]
    FILES[(Local file storage)]
  end
  UI --> API; MAP --> API; CHARTS --> API
  API --> AUTH; API --> SVC
  SVC --> GEO; SVC --> ML; SVC --> PDF; SVC --> DB
  GEO --> SAT; ML --> DB; PDF --> FILES
```

## Data flow

```mermaid
flowchart LR
  A[Sentinel-2 scene] --> B[Mask clouds/shadow + no-data]
  B --> C[MNDWI / NDVI / NDBI / BSI]
  C --> D[Water mask at threshold]
  D --> E[Raster to vector + clean + validate]
  E --> F[Water loss / gain / persistent - area in UTM 43N]
  F --> G[ML classify changed pixels]
  G --> H[Candidate score + land-use class]
  H --> I[Officer review -> decision]
  I --> J[PDF report]
```

## Quick start (Docker)

```bash
cp .env.example .env
docker compose up --build -d
docker compose exec backend alembic upgrade head
docker compose exec backend python /database/seeds/seed.py
```

Then open http://localhost:3010 and log in with the demo credentials below. Default local host ports are frontend `3010`, backend `8010` and PostgreSQL `5433` (container ports remain `3000`, `8000` and `5432`). Override them with `FRONTEND_HOST_PORT`, `BACKEND_HOST_PORT`, `POSTGRES_HOST_PORT` and `NEXT_PUBLIC_API_URL` in `.env`.

## Quick start (local)

See `docs/DEPLOYMENT.md`.

## Demo login credentials

| Role | Email | Password |
| --- | --- | --- |
| Officer | `officer@ripple.app` | `officer123` |
| Citizen | `citizen@ripple.app` | `citizen123` |

## Documentation

- `docs/ARCHITECTURE.md` - components and boundaries
- `docs/API.md` - REST endpoints
- `docs/GEOSPATIAL_METHODOLOGY.md` - indices, water extraction, change detection, CRS
- `docs/ML_METHODOLOGY.md` - features, training, evaluation, candidate scoring
- `docs/DATABASE.md` - schema and migrations
- `docs/DEPLOYMENT.md` - setup, testing, troubleshooting

## Tests

```bash
# Geospatial + ML (pure Python)
python -m pytest geospatial/tests ml/tests -q

# Backend (requires PostGIS running and DATABASE_URL set)
python -m pytest backend/tests -q

# Frontend
cd frontend && npm run typecheck && npm run build
```

