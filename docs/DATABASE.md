# Database

PostgreSQL with PostGIS. All geometries use SRID 4326 (WGS84) in the database; area calculations are performed in EPSG:32643 and only the resulting numbers are stored.

## Tables

`users`, `roles`, `lakes`, `lake_boundaries`, `satellite_scenes`, `analysis_runs`, `water_observations`, `water_change_features`, `land_use_predictions`, `encroachment_candidates`, `ml_models`, `ml_training_runs`, `citizen_reports`, `officer_reviews`, `audit_logs`.

Foreign keys, indexes (including GiST spatial indexes on geometry columns), created/updated timestamps and JSON metadata columns are defined in `backend/app/models/`.

Raster files are not stored in DB rows; only file-path references are stored.

## Migrations

```bash
alembic upgrade head
alembic downgrade base
```

Alembic config is `backend/alembic.ini` (run commands from `backend/`); the initial migration creates the PostGIS extension and all tables. `app.core.database.init_db()` also creates the extension and tables on application startup for convenience.

## Demo seed

```bash
python database/seeds/seed.py
```

Demo lakes and measurements are flagged `is_demo=True` and must never be presented as real observations.
