def test_create_report(client, citizen_headers):
    r = client.post("/reports", data={"latitude":12.97,"longitude":77.61,"description":"demo report"}, headers=citizen_headers)
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "submitted"
    rid = r.json()["id"]
    assert client.get(f"/reports/{rid}", headers=citizen_headers).status_code == 200

def test_reports_list_scoped(client, citizen_headers, officer_headers):
    assert client.get("/reports", headers=citizen_headers).status_code == 200
    assert client.get("/reports", headers=officer_headers).status_code == 200

def test_pdf_report(client, officer_headers):
    r = client.post("/lakes", json={"name":"PDF Test Lake","district":"Test"}, headers=officer_headers)
    lid = r.json()["id"]
    p = client.get(f"/reports/lake/{lid}/pdf", headers=officer_headers)
    assert p.status_code == 200 and p.content[:4] == b"%PDF"
