# API

Interactive OpenAPI documentation is available at `/docs` (Swagger) and `/redoc` (ReDoc) when the backend is running.

All endpoints except `/auth/login`, `/auth/register`, `/health` and `/` require `Authorization: Bearer <token>`.

## Auth
- `POST /auth/register` - create a user (default role citizen)
- `POST /auth/login` - obtain JWT
- `GET /auth/me` - current user

## Lakes
- `GET /lakes?q=&district=&status=&page=&page_size=` - paginated directory
- `GET /lakes/stats/summary` - aggregate counts
- `GET /lakes/{id}` - lake detail
- `POST /lakes` - create (officer/admin)
- `PUT /lakes/{id}` - update (officer/admin)
- `POST /lakes/{id}/analyze?period=annual|pre_post_monsoon|post_monsoon_yearly|pre_monsoon_yearly` - run real Sentinel-2 STAC ingestion and water-change analysis (officer/admin). `pre_post_monsoon` compares pre-monsoon (Mar-May 2023) with post-monsoon (Sep-Nov 2023), about six months apart; yearly presets compare the same season across years to reduce seasonal confounding. Returns scene IDs, acquisition dates, T1/T2 areas, loss/gain, effective thresholds and the ML model version used for candidate classification, or `unavailable_data` when no valid water can be extracted.

## Monitoring
- `GET /lakes/{id}/observations` - satellite observations
- `GET /lakes/{id}/changes` - change features
- `GET /lakes/{id}/changes/summary` - water-area summary
- `GET /lakes/{id}/geojson` - change layers in WGS84 GeoJSON

## Encroachment
- `GET /encroachments?lake_id=&review_status=&min_confidence=` - candidates
- `GET /encroachments/geojson` - candidate polygons
- `GET /encroachments/{id}` - candidate detail
- `PATCH /encroachments/{id}/review` - record decision (officer/admin)

## ML
- `GET /ml/status` - trained/untrained/experimental state
- `GET /ml/models` - model registry
- `POST /ml/train` - train from a labeled CSV or clearly-labeled example data (officer/admin)
- `POST /ml/predict` - inference

## Reports
- `POST /reports` - submit a citizen report (multipart: lake_id, latitude, longitude, title, description, photos)
- `GET /reports` - list (citizens see only their own; officers see all)
- `GET /reports/{id}` - detail
- `GET /reports/lake/{id}/pdf` - downloadable PDF monitoring report

## Officer
- `GET /officer/dashboard` - aggregates and review history (officer/admin)
- `GET /officer/cases` - candidate cases (officer/admin)
- `POST /officer/reviews` - record a review (officer/admin)

## Overview
- `GET /overview` - dashboard metrics and recent activity

Errors use a consistent `{"detail": "..."}` body with appropriate HTTP status codes (400/401/403/404).
