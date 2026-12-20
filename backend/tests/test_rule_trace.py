import json
from pathlib import Path
import jsonschema
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

SCHEMA = json.loads((Path(__file__).resolve().parents[2] / "docs" / "rule_trace_schema.json").read_text())
client = TestClient(app)
PW = "lahore bakery 2026"


def test_every_saved_trace_matches_the_schema_and_detail_page_is_unchanged():  # SREE-13
    client.post("/auth/register", json={"email": "trace@x.com", "password": PW})
    t = client.post("/auth/login", json={"email": "trace@x.com", "password": PW}).json()["access_token"]
    h = {"Authorization": "Bearer " + t}
    client.put("/profile/sector", json={"sector": "agency"}, headers=h)
    q = client.get("/questionnaire", headers=h).json()
    keys = [x["key"] for c in q["categories"] for x in c["questions"]]
    answers = {k: ("dk" if i % 4 == 0 else i % 3) for i, k in enumerate(keys)}  # mix of answers incl. I don't know
    client.put("/profile/answers", json={"answers": answers}, headers=h)
    assert client.post("/profile/submit", headers=h).status_code == 200
    with SessionLocal() as db:
        rows = db.query(models.RiskScore).join(models.User, models.User.id == models.RiskScore.user_id) \
            .filter(models.User.email == "trace@x.com").all()
        assert len(rows) == 14
        for r in rows:
            jsonschema.validate(r.rule_trace, SCHEMA)
            assert r.rule_trace["rule_score"] == r.rule_score and r.rule_trace["reasons"] == r.reasons
    d = client.get(f"/risks/{keys[0]}", headers=h).json()  # what the detail page shows has not changed
    assert set(d) == {"key", "name", "category", "score", "level", "severity", "likelihood", "hiddenness", "reasons"}
    assert d["reasons"][2].startswith("Rule score =")
