"""Tiny migration runner.   python -m migrations.runner up      (apply all new migrations)
                           python -m migrations.runner down     (roll back the last one)
                           python -m migrations.runner status"""
import importlib
import sys
from sqlalchemy import text

MIGRATIONS = ["m001_login_lock", "m002_rule_trace"]


def _ensure(conn):
    conn.execute(text("CREATE TABLE IF NOT EXISTS schema_migrations "
                      "(name VARCHAR(100) PRIMARY KEY, applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"))


def _applied(conn):
    return [r[0] for r in conn.execute(text("SELECT name FROM schema_migrations ORDER BY applied_at, name"))]


def up(engine):
    done = []
    with engine.begin() as conn:
        _ensure(conn)
        have = set(_applied(conn))
        for name in MIGRATIONS:
            if name in have:
                continue
            importlib.import_module(f"migrations.{name}").up(conn)
            conn.execute(text("INSERT INTO schema_migrations (name) VALUES (:n)"), {"n": name})
            done.append(name)
    return done


def down(engine):
    with engine.begin() as conn:
        _ensure(conn)
        have = [n for n in MIGRATIONS if n in set(_applied(conn))]
        if not have:
            return None
        name = have[-1]
        importlib.import_module(f"migrations.{name}").down(conn)
        conn.execute(text("DELETE FROM schema_migrations WHERE name = :n"), {"n": name})
        return name


if __name__ == "__main__":
    from app.database import engine
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "up":
        print("applied:", up(engine) or "nothing new")
    elif cmd == "down":
        print("rolled back:", down(engine) or "nothing to roll back")
    else:
        with engine.begin() as c:
            _ensure(c)
            print("applied migrations:", _applied(c))
