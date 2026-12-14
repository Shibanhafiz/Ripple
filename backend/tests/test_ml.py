def test_ml_status(client, officer_headers):
    r = client.get("/ml/status", headers=officer_headers)
    assert r.status_code == 200 and r.json()["status"] in ("untrained","trained","experimental")

def test_ml_train_without_data(client, officer_headers):
    r = client.post("/ml/train", json={}, headers=officer_headers)
    assert r.status_code == 200 and r.json()["status"] in ("no_labeled_data","insufficient_data","trained","experimental")

def test_ml_predict_without_model(client, officer_headers):
    import os
    # ensure no artifact for this version
    r = client.post("/ml/predict", json={"model_version":"nonexistent","samples":[{}]}, headers=officer_headers)
    assert r.status_code == 200 and r.json()["predictions"] == []
