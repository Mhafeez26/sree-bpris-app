import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register():
    r = client.post("/auth/register", json={"email": "a@x.com", "password": "lahore bakery 2026"})
    assert r.status_code == 201


def test_weak_password_refused():
    r = client.post("/auth/register", json={"email": "b@x.com", "password": "bakery7"})
    assert r.status_code == 400
