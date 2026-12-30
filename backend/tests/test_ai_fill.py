import json
import httpx
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import ai_service
from app.database import SessionLocal
from app import models

client = TestClient(app)
PW = "lahore bakery 2026"


def login(email):
    client.post("/auth/register", json={"email": email, "password": PW})
    t = client.post("/auth/login", json={"email": email, "password": PW}).json()["access_token"]
    h = {"Authorization": f"Bearer {t}"}
    client.put("/profile/sector", json={"sector": "ecommerce"}, headers=h)
    return h


def answers_of(email):
    with SessionLocal() as db:
        u = db.query(models.User).filter_by(email=email).first()
        p = db.query(models.BusinessProfile).filter_by(user_id=u.id).first()
        return dict(p.answers or {})


def test_ai_returns_suggestions_and_saves_nothing(monkeypatch):  # AC1 + AC2
    monkeypatch.setenv("AI_PROVIDER", "mock")
    h = login("ai1@x.com")
    r = client.post("/profile/ai-fill", headers=h,
                    json={"description": "We sell online. Most orders come from one client and we have one supplier."})
    assert r.status_code == 200
    s = r.json()["suggestions"]
    assert s["revenue_concentration"] == 2 and s["supplier_dependency"] == 2
    assert answers_of("ai1@x.com") == {}  # nothing saved until the owner confirms


def test_owner_confirms_then_saves(monkeypatch):  # AC2
    monkeypatch.setenv("AI_PROVIDER", "mock")
    h = login("ai2@x.com")
    s = client.post("/profile/ai-fill", headers=h, json={"description": "one client brings most income"}).json()["suggestions"]
    assert client.put("/profile/answers", headers=h, json={"answers": s}).status_code == 200
    assert answers_of("ai2@x.com") == s


def test_api_failure_falls_back_to_manual_form(monkeypatch):  # AC3
    monkeypatch.setenv("AI_PROVIDER", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setattr(ai_service.time, "sleep", lambda s: None)
    calls = []

    def boom(*a, **k):
        calls.append(1)
        raise httpx.ConnectError("down")
    monkeypatch.setattr(ai_service.httpx, "post", boom)
    h = login("ai3@x.com")
    r = client.post("/profile/ai-fill", headers=h, json={"description": "we sell shoes"})
    assert r.status_code == 503 and "by hand" in r.json()["detail"]
    assert len(calls) == 3  # NFR-03: retried 3 times
    first = client.get("/questionnaire", headers=h).json()["categories"][0]["questions"][0]["key"]
    assert client.put("/profile/answers", headers=h, json={"answers": {first: 0}}).status_code == 200


REPLY = '{"answers": {"revenue_concentration": "More than 50%", "supplier_dependency": "Maybe"}}'


@pytest.mark.parametrize("provider, key_name, reply", [
    ("gemini", "GEMINI_API_KEY", {"candidates": [{"content": {"parts": [{"text": REPLY}]}}]}),
    ("claude", "ANTHROPIC_API_KEY", {"content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": REPLY}]}),
])
def test_answer_is_read_from_each_provider(monkeypatch, provider, key_name, reply):
    monkeypatch.setenv("AI_PROVIDER", provider)
    monkeypatch.setenv(key_name, "secret-key")
    sent = []
    monkeypatch.setattr(ai_service.httpx, "post",
                        lambda url, **kw: sent.append((url, kw["headers"])) or httpx.Response(200, json=reply))
    r = client.post("/profile/ai-fill", headers=login(f"{provider}@x.com"), json={"description": "one client"})
    assert r.json()["suggestions"] == {"revenue_concentration": 2}
    url, headers = sent[0]
    assert "secret-key" in headers.values() and "secret-key" not in url


def test_no_key_gives_503_not_a_crash(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "claude")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    h = login("ai4@x.com")
    assert client.post("/profile/ai-fill", headers=h, json={"description": "x"}).status_code == 503


def test_invalid_json_and_bad_values_are_dropped(monkeypatch):  # answer validation
    monkeypatch.setenv("AI_PROVIDER", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    h = login("ai5@x.com")
    monkeypatch.setattr(ai_service, "call_llm", lambda p: "not json at all")
    assert client.post("/profile/ai-fill", headers=h, json={"description": "x"}).status_code == 503
    bad = json.dumps({"answers": {"revenue_concentration": 1, "supplier_dependency": 9,
                                  "made_up_key": 0, "cash_flow_timing": "1", "key_person_dependency": True}})
    monkeypatch.setattr(ai_service, "call_llm", lambda p: "```json\n" + bad + "\n```")
    r = client.post("/profile/ai-fill", headers=h, json={"description": "x"})
    assert r.json()["suggestions"] == {"revenue_concentration": 1}


def test_prompt_has_no_email_or_account_data(monkeypatch):  # NFR-16
    seen = []
    monkeypatch.setenv("AI_PROVIDER", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setattr(ai_service, "call_llm", lambda p: seen.append(p) or '{"answers": {"revenue_concentration": 0}}')
    h = login("secret.owner@x.com")
    client.post("/profile/ai-fill", headers=h, json={"description": "I sell shoes"})
    assert seen and "secret.owner" not in seen[0] and "@" not in seen[0]


def test_empty_or_too_long_text_refused(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")
    h = login("ai6@x.com")
    assert client.post("/profile/ai-fill", headers=h, json={"description": "   "}).status_code == 400
    assert client.post("/profile/ai-fill", headers=h, json={"description": "a" * 2001}).status_code == 400


def test_ai_fill_needs_login():
    assert client.post("/profile/ai-fill", json={"description": "x"}).status_code == 401
