import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
from fastapi.testclient import TestClient
from app.main import app
from app import login_limiter

client = TestClient(app)


def test_register_and_login():
    r = client.post("/auth/register", json={"email": "a@x.com", "password": "lahore bakery 2026"})
    assert r.status_code == 201
    r = client.post("/auth/login", json={"email": "a@x.com", "password": "lahore bakery 2026"})
    assert r.status_code == 200 and "access_token" in r.json()


def test_weak_password_refused():
    r = client.post("/auth/register", json={"email": "b@x.com", "password": "bakery7"})
    assert r.status_code == 400


def test_five_wrong_passwords_lock():
    client.post("/auth/register", json={"email": "c@x.com", "password": "lahore bakery 2026"})
    for _ in range(5):
        assert client.post("/auth/login", json={"email": "c@x.com", "password": "wrong-one-1"}).status_code == 401
    assert client.post("/auth/login", json={"email": "c@x.com", "password": "lahore bakery 2026"}).status_code == 423
    login_limiter.reset("c@x.com")
