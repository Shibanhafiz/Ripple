import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import app
from app.core.database import engine, Base, SessionLocal
from app.core.config import settings
from app.services.auth import ensure_demo_users

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    with engine.begin() as c:
        c.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    Base.metadata.create_all(bind=engine)
    db = SessionLocal(); ensure_demo_users(db); db.close()
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c

def token(client, email="officer@ripple.app", password="officer123"):
    r = client.post("/auth/login", json={"email":email,"password":password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

@pytest.fixture()
def officer_headers(client):
    return {"Authorization": f"Bearer {token(client)}"}

@pytest.fixture()
def citizen_headers(client):
    return {"Authorization": f"Bearer {token(client,'citizen@ripple.app','citizen123')}"}

