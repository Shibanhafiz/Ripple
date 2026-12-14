Database migrations are managed by Alembic. The initial migration creates the PostGIS extension and all tables.

Commands (from repository root or backend/):
  alembic upgrade head
  alembic downgrade base

Demo data:
  python database/seeds/seed.py

All demo records carry is_demo=True and must never be presented as real observations.
