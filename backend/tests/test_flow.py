from fastapi.testclient import TestClient
from app.main import app
from app import scoring
import pytest

client = TestClient(app)
PW = "lahore bakery 2026"


def make_user(email):
    client.post("/auth/register", json={"email": email, "password": PW})
    t = client.post("/auth/login", json={"email": email, "password": PW}).json()["access_token"]
    return {"Authorization": "Bearer " + t}


def answer_all(h, value):
    q = client.get("/questionnaire", headers=h).json()
    keys = [x["key"] for c in q["categories"] for x in c["questions"]]
    r = client.put("/profile/answers", json={"answers": {k: value for k in keys}}, headers=h)
    assert r.status_code == 200
    return keys


def test_sectors_and_questionnaire_shape():  # SREE-3, SREE-4
    h = make_user("s1@x.com")
    assert len(client.get("/sectors").json()) == 3
    assert client.get("/questionnaire", headers=h).status_code == 409  # sector first
    assert client.put("/profile/sector", json={"sector": "nope"}, headers=h).status_code == 400
    client.put("/profile/sector", json={"sector": "food"}, headers=h)
    q = client.get("/questionnaire", headers=h).json()
    assert len(q["categories"]) == 7
    assert sum(len(c["questions"]) for c in q["categories"]) == 14  # 8 universal + 6 sector


def test_invalid_answer_refused():  # SREE-4
    h = make_user("s2@x.com")
    client.put("/profile/sector", json={"sector": "agency"}, headers=h)
    assert client.put("/profile/answers", json={"answers": {"revenue_concentration": 9}}, headers=h).status_code == 400
    assert client.put("/profile/answers", json={"answers": {"fake_key": 1}}, headers=h).status_code == 400


def test_review_then_submit_needs_all_answers():  # SREE-5
    h = make_user("s3@x.com")
    client.put("/profile/sector", json={"sector": "ecommerce"}, headers=h)
    client.put("/profile/answers", json={"answers": {"revenue_concentration": 1}}, headers=h)
    rev = client.get("/profile/review", headers=h).json()
    assert rev["missing"] == 13
    assert client.post("/profile/submit", headers=h).status_code == 422


def test_rule_score_formula():  # SREE-6, matches SRS: all 2 -> 25, all 3 -> 50, all 4 -> 75, all 5 -> 100
    assert [scoring.rule_score(n, n, n) for n in (1, 2, 3, 4, 5)] == [0, 25, 50, 75, 100]
    with pytest.raises(ValueError):
        scoring.rule_score(0, 3, 3)
    with pytest.raises(ValueError):
        scoring.rule_score(3, 6, 3)
    assert [scoring.level_for(s) for s in (25, 26, 50, 51, 75, 76)] == ["Low", "Medium", "Medium", "High", "High", "Critical"]


def test_full_flow_dashboard_detail_actions():  # SREE-7, 8, 9
    h = make_user("s4@x.com")
    client.put("/profile/sector", json={"sector": "food"}, headers=h)
    answer_all(h, 2)
    assert client.post("/profile/submit", headers=h).json()["scored"] == 14
    risks = client.get("/risks", headers=h).json()["risks"]
    assert len(risks) == 14 and risks[0]["score"] >= risks[-1]["score"]
    top = risks[0]
    d = client.get(f"/risks/{top['key']}", headers=h).json()
    assert d["reasons"] and d["level"] == top["level"]
    a = client.get(f"/risks/{top['key']}/actions", headers=h).json()
    assert len(a["steps"]) == 3
    assert len(client.get("/actions", headers=h).json()["actions"]) == 14


def test_low_risk_has_no_action_steps():  # SREE-9
    h = make_user("s5@x.com")
    client.put("/profile/sector", json={"sector": "ecommerce"}, headers=h)
    answer_all(h, 0)
    client.post("/profile/submit", headers=h)
    low = [r for r in client.get("/risks", headers=h).json()["risks"] if r["level"] == "Low"]
    assert low
    assert client.get(f"/risks/{low[0]['key']}/actions", headers=h).json()["steps"] == []


def test_users_see_only_own_data():  # NFR-15
    a, b = make_user("own1@x.com"), make_user("own2@x.com")
    client.put("/profile/sector", json={"sector": "food"}, headers=a)
    answer_all(a, 2)
    client.post("/profile/submit", headers=a)
    assert client.get("/risks", headers=b).json()["risks"] == []
    assert client.get("/risks/revenue_concentration", headers=b).status_code == 404
    assert client.get("/risks").status_code == 401


def test_admin_events():  # SREE-10
    admin, owner = make_user("admin@x.com"), make_user("ev1@x.com")
    client.put("/profile/sector", json={"sector": "food"}, headers=owner)
    assert client.post("/admin/events", json={"title": "Fuel price rise", "description": "LPG up 20%"}, headers=owner).status_code == 403
    assert client.post("/admin/events", json={"title": "Fuel price rise", "description": "LPG up 20%", "sector": "food"}, headers=admin).status_code == 201
    client.post("/admin/events", json={"title": "Ad payments blocked", "description": "Agencies hit", "sector": "agency"}, headers=admin)
    titles = [e["title"] for e in client.get("/events", headers=owner).json()["events"]]
    assert "Fuel price rise" in titles and "Ad payments blocked" not in titles
