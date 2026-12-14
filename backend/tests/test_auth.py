def test_health(client):
    assert client.get("/health").json() == {"status":"ok"}

def test_login_officer(client, officer_headers):
    assert "Bearer" in officer_headers["Authorization"]

def test_login_citizen(client, citizen_headers):
    assert "Bearer" in citizen_headers["Authorization"]

def test_wrong_password(client):
    r = client.post("/auth/login", json={"email":"officer@ripple.app","password":"wrong"})
    assert r.status_code == 401

def test_me(client, officer_headers):
    r = client.get("/auth/me", headers=officer_headers)
    assert r.status_code == 200 and r.json()["email"] == "officer@ripple.app"

def test_no_token(client):
    assert client.get("/auth/me").status_code in (401,403)

