def test_list_lakes_empty_or_seeded(client, officer_headers):
    r = client.get("/lakes?page=1&page_size=5", headers=officer_headers)
    assert r.status_code == 200 and "items" in r.json() and "total" in r.json()

def test_get_missing_lake(client, officer_headers):
    assert client.get("/lakes/999999", headers=officer_headers).status_code == 404

def test_stats(client, officer_headers):
    r = client.get("/lakes/stats/summary", headers=officer_headers)
    assert r.status_code == 200 and "total_lakes" in r.json()

def test_overview(client, officer_headers):
    r = client.get("/overview", headers=officer_headers)
    assert r.status_code == 200 and "candidate_alerts" in r.json()

def test_observations_and_changes(client, officer_headers):
    r = client.get("/lakes", headers=officer_headers)
    items = r.json()["items"]
    if not items: return
    lid = items[0]["id"]
    assert client.get(f"/lakes/{lid}/observations", headers=officer_headers).status_code == 200
    assert client.get(f"/lakes/{lid}/changes", headers=officer_headers).status_code == 200
    g = client.get(f"/lakes/{lid}/geojson", headers=officer_headers)
    assert g.status_code == 200 and g.json()["type"] == "FeatureCollection"
