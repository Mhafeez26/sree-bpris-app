from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text, inspect
from app.main import app
from app.database import engine, SessionLocal
from app import models
import migrations.runner as runner

PW = "lahore bakery 2026"


def new_user(email):
    c = TestClient(app)
    assert c.post("/auth/register", json={"email": email, "password": PW}).status_code == 201
    return c


def fail(c, email, n):
    for _ in range(n):
        assert c.post("/auth/login", json={"email": email, "password": "wrong-pass-1"}).status_code == 401


def test_lock_survives_server_restart():  # SREE-12 acceptance 1
    c = new_user("lock1@x.com")
    fail(c, "lock1@x.com", 5)
    engine.dispose()                  # simulate a restart: nothing stays in app memory
    c2 = TestClient(app)
    r = c2.post("/auth/login", json={"email": "lock1@x.com", "password": PW})
    assert r.status_code == 423 and "15 minutes" in r.json()["detail"]
    with SessionLocal() as db:
        u = db.query(models.User).filter_by(email="lock1@x.com").one()
        assert u.failed_login_count == 5 and u.locked_until > datetime.utcnow() + timedelta(minutes=14)


def test_correct_login_resets_count():  # SREE-12 acceptance 2
    c = new_user("lock2@x.com")
    fail(c, "lock2@x.com", 3)
    assert c.post("/auth/login", json={"email": "lock2@x.com", "password": PW}).status_code == 200
    with SessionLocal() as db:
        assert db.query(models.User).filter_by(email="lock2@x.com").one().failed_login_count == 0
    fail(c, "lock2@x.com", 4)  # would have locked if the count had not been reset
    assert c.post("/auth/login", json={"email": "lock2@x.com", "password": PW}).status_code == 200


def test_lock_ends_after_the_pause():
    c = new_user("lock3@x.com")
    fail(c, "lock3@x.com", 5)
    with SessionLocal() as db:
        u = db.query(models.User).filter_by(email="lock3@x.com").one()
        u.locked_until = datetime.utcnow() - timedelta(seconds=1)
        db.commit()
    assert c.post("/auth/login", json={"email": "lock3@x.com", "password": PW}).status_code == 200
    with SessionLocal() as db:
        assert db.query(models.User).filter_by(email="lock3@x.com").one().failed_login_count == 0


def test_register_still_works_and_unknown_email_message_same():  # ripple check on SREE-1
    c = new_user("lock4@x.com")
    r = c.post("/auth/login", json={"email": "nobody@x.com", "password": "whatever-123"})
    r2 = c.post("/auth/login", json={"email": "lock4@x.com", "password": "whatever-123"})
    assert r.status_code == r2.status_code == 401 and r.json() == r2.json()
    assert c.post("/auth/register", json={"email": "lock4@x.com", "password": PW}).status_code == 409


def test_migration_up_and_rollback(tmp_path):  # SREE-21
    e = create_engine(f"sqlite:///{tmp_path/'v1.db'}")
    with e.begin() as conn:  # a v1.0 database without the v2.0 columns
        conn.execute(text("CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR(255), password_hash VARCHAR(255))"))
        conn.execute(text("INSERT INTO users (email, password_hash) VALUES ('old@x.com', 'h')"))
        conn.execute(text("CREATE TABLE risk_scores (id INTEGER PRIMARY KEY, user_id INTEGER, risk_key VARCHAR(60), reasons JSON)"))
    assert runner.up(e) == ["m001_login_lock", "m002_rule_trace"]
    users = {c["name"] for c in inspect(e).get_columns("users")}
    assert {"failed_login_count", "locked_until"} <= users
    assert "rule_trace" in {c["name"] for c in inspect(e).get_columns("risk_scores")}
    with e.begin() as conn:
        assert conn.execute(text("SELECT failed_login_count FROM users")).scalar() == 0  # old rows keep working
    assert runner.up(e) == []                      # safe to run twice
    assert runner.down(e) == "m002_rule_trace"     # roll back one step at a time
    assert runner.down(e) == "m001_login_lock"
    assert "locked_until" not in {c["name"] for c in inspect(e).get_columns("users")}
    assert "rule_trace" not in {c["name"] for c in inspect(e).get_columns("risk_scores")}
