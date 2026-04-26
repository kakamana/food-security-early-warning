from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_assess_known_country():
    r = client.post("/assess", json={"country": "Yemen"})
    assert r.status_code == 200
    body = r.json()
    assert body["country"] == "Yemen"
    assert "risk_level" in body
    assert "signal_breakdown" in body
    assert "change_points" in body
    assert "lead_time_months" in body


def test_assess_unknown_country():
    r = client.post("/assess", json={"country": "Atlantis"})
    assert r.status_code == 404


def test_panel_has_required_columns():
    from food_security.data import make_panel

    df = make_panel(seed=42).head(50)
    for col in ["country", "month", "food_price_index", "ndvi_mean",
                "ndvi_anomaly", "rainfall_mm", "temp_anomaly",
                "conflict_events", "food_security_label"]:
        assert col in df.columns
