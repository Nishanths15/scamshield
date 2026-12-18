from fastapi.testclient import TestClient

from scamshield.scenarios import SCENARIOS


def client(model_dir):
    from scamshield.api import app
    return TestClient(app)


def test_health_and_scenarios(model_dir):
    with client(model_dir) as c:
        assert c.get("/health").json()["status"] == "ok"
        assert len(c.get("/scenarios").json()) == len(SCENARIOS)


def test_score_endpoint(model_dir):
    body = dict(SCENARIOS[0]["request"], lang="hi")
    with client(model_dir) as c:
        r = c.post("/score", json=body)
        assert r.status_code == 200
        data = r.json()
        assert data["risk_level"] == "high" and data["language"] == "hi"


def test_validation_rejects_bad_input(model_dir):
    with client(model_dir) as c:
        assert c.post("/score", json={"amount": -5}).status_code == 422
        assert c.post("/score", json={"amount": 100, "hour": 30}).status_code == 422
        assert c.post("/score", json={"amount": 100, "lang": "fr"}).status_code == 422


def test_demo_ui_is_served(model_dir):
    with client(model_dir) as c:
        r = c.get("/")
        assert r.status_code == 200 and "ScamShield" in r.text
