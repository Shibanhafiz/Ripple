def test_citizen_cannot_create_lake(client, citizen_headers):
    r = client.post("/lakes", json={"name":"X"}, headers=citizen_headers)
    assert r.status_code == 403

def test_officer_can_create_and_update_lake(client, officer_headers):
    r = client.post("/lakes", json={"name":"Test Lake","district":"Test"}, headers=officer_headers)
    assert r.status_code == 200, r.text
    lid = r.json()["id"]
    r2 = client.put(f"/lakes/{lid}", json={"status":"analyzed"}, headers=officer_headers)
    assert r2.status_code == 200 and r2.json()["status"] == "analyzed"

def test_citizen_cannot_access_officer_dashboard(client, citizen_headers):
    assert client.get("/officer/dashboard", headers=citizen_headers).status_code == 403

def test_officer_dashboard(client, officer_headers):
    r = client.get("/officer/dashboard", headers=officer_headers)
    assert r.status_code == 200 and "candidate_cases" in r.json()
