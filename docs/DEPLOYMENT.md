# Deployment

## Docker (recommended)

```bash
cp .env.example .env
docker compose up --build -d
docker compose exec backend alembic upgrade head
docker compose exec backend python /database/seeds/seed.py
```

Services: `db` (PostGIS, container :5432 → host :5433), `backend` (FastAPI, container :8000 → host :8010), `frontend` (Next.js, container :3000 → host :3010). These host ports are the defaults in `docker-compose.yml` and can be overridden via `POSTGRES_HOST_PORT`, `BACKEND_HOST_PORT` and `FRONTEND_HOST_PORT`. Backend reaches the database at `db:5432` (Compose service name and internal port), never `localhost`. Set `NEXT_PUBLIC_API_URL` to the browser-reachable backend URL (default `http://localhost:8010`) before building the frontend image.

## Local development

Backend:
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg2://ripple:ripple@localhost:5432/ripple
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Start PostGIS locally (e.g. Docker) and run the seed script.

## Geospatial / ML setup

```bash
pip install -r backend/requirements.txt
python -m pytest geospatial/tests ml/tests -q
```

Real imagery requires `COPERNICUS_USERNAME` / `COPERNICUS_PASSWORD` (or a STAC provider). Without them the platform operates in honest unavailable/demo mode.

## Training

```bash
# With a labeled dataset
ML_TRAINING_DATA=/path/to/labels.csv
curl -X POST http://localhost:8000/ml/train -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"data_path":"/path/to/labels.csv"}'

# Clearly-labeled example data (marks model experimental)
curl -X POST http://localhost:8000/ml/train -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"use_example":true}'
```

## Testing

```bash
python -m pytest geospatial/tests ml/tests -q
python -m pytest backend/tests -q
cd frontend && npm run typecheck && npm run lint && npm run build
```

## Troubleshooting

- **Backend cannot connect to DB**: ensure PostGIS is up and `DATABASE_URL` is correct; the backend creates the `postgis` extension on startup.
- **Leaflet tiles not showing**: the app loads OpenStreetMap tiles; ensure browser network access.
- **Map is blank on SSR**: maps are dynamically imported with `ssr:false`; open in a browser.
- **No imagery results**: expected without credentials; demo data is labeled clearly.
- **TypeScript errors**: run `npm install` then `npm run typecheck`.

## Secrets

Never commit real credentials. `.env.example` contains only development placeholders.
